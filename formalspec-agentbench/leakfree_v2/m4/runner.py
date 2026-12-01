"""M4: one container run per candidate, shared by every arm.

Applies the candidate patch on the base commit, then adds all generated test files (each a
new-file diff with a distinct name), runs every pytest node in its own pytest process, and
runs the Agentless-style scripts. Raw outcomes are recorded; mapping them to scores (e.g.
patch-caused errors on base-valid tests = failures) happens in m4/eval.py.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from structured_runner import _junit_status  # noqa: E402


def _failure_trace(junit: Path) -> str:
    try:
        tc = next(ET.parse(junit).iter("testcase"))
    except (ET.ParseError, OSError, StopIteration):
        return ""
    el = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
    return "" if el is None else ((el.get("message") or "") + "\n" + (el.text or ""))[-1500:]


def strip_binary_hunks(patch: str) -> tuple[str, int]:
    """Drop per-file diffs that are binary (agent leftovers such as core dumps); they cannot be
    applied without full index lines and never carry source changes. Applied to every candidate."""
    parts = patch.split("\ndiff --git ")
    head, rest = parts[0], parts[1:]
    chunks = [head] + ["diff --git " + c for c in rest] if not head.startswith("diff --git ") else \
        [head] + ["diff --git " + c for c in rest]
    keep = [c for c in chunks if "GIT binary patch" not in c and not ("Binary files " in c and " differ" in c)]
    out = "\n".join(k.rstrip("\n") for k in keep if k.strip())
    return (out + "\n" if out else ""), len(chunks) - len(keep)


def run_candidate(inst: dict, candidate_patch: str, test_patches: list[str], nodes: list[str],
                  scripts: dict[str, str], timeout_s: int = 2400, keep_detail: bool = False) -> dict:
    """keep_detail: also return, for every non-passing node, its failure trace and the test's source
    (read inside the container), for requirement-level adjudication (dev exploration, M4 v2)."""
    tmp = Path(tempfile.mkdtemp(prefix="m4run_"))
    candidate_patch, n_binary = strip_binary_hunks(candidate_patch)
    (tmp / "candidate.patch").write_text(candidate_patch)
    for i, tp in enumerate(test_patches):
        (tmp / f"tests_{i}.patch").write_text(tp)
    (tmp / "nodes.json").write_text(json.dumps(nodes))
    names = sorted(scripts)
    for j, name in enumerate(names):
        (tmp / f"script_{j}.py").write_text(scripts[name])
    exports = "".join(f"export {k}={json.dumps(str(v))}\n" for k, v in inst.get("test_env", {}).items())
    xvfb = "Xvfb :99 -screen 0 1024x768x24 &>/dev/null & sleep 1; export DISPLAY=:99\n" \
        if "qutebrowser" in inst["instance_id"] else ""
    script_loop = (f"for j in $(seq 0 {len(names) - 1}); do cp /x/script_$j.py ./reproduce_bug_m4_$j.py; "
                   "timeout 120 python3 reproduce_bug_m4_$j.py > /x/sout_$j.txt 2>&1; rm -f reproduce_bug_m4_$j.py; done"
                   ) if names else ""
    (tmp / "run.sh").write_text(f"""set +e
{exports}{xvfb}cd /app 2>/dev/null || cd /testbed || exit 97
git reset -q --hard {inst['base_commit']} && git clean -fdq
# same fallback chain as SWE-bench Pro V2's PatchReplayAgent
if [ -s /x/candidate.patch ]; then git apply /x/candidate.patch 2>/dev/null || git apply --3way /x/candidate.patch 2>/dev/null || patch --batch --fuzz=3 -p1 -i /x/candidate.patch >/dev/null 2>&1 || {{ echo APPLY_CANDIDATE_FAIL; exit 95; }}; fi
for f in /x/tests_*.patch; do [ -s "$f" ] && git apply "$f" 2>/dev/null || echo "TESTPATCH_FAIL $f"; done
python3 - <<'PY'
import json, pathlib, subprocess
nodes = json.load(open('/x/nodes.json'))
for i, node in enumerate(nodes):
    with open(f'/x/output_{{i}}.txt', 'w') as fh:
        try:
            rc = subprocess.call(['python3', '-m', 'pytest', '-p', 'no:cacheprovider', '-q', '--tb=short',
                                  '--junitxml', f'/x/junit_{{i}}.xml', node], stdout=fh, stderr=subprocess.STDOUT, timeout=300)
        except subprocess.TimeoutExpired:
            rc = 124
    pathlib.Path(f'/x/return_{{i}}.txt').write_text(str(rc))
    if rc != 0 and {keep_detail!r}:
        import ast
        path, *names = node.split('::')
        names = [n.split('[')[0] for n in names]
        try:
            src = open(path).read(); body = ast.parse(src).body; seg = None
            for n in names:
                hit = [d for d in body if getattr(d, 'name', None) == n]
                if not hit:
                    break
                seg, body = hit[0], getattr(hit[0], 'body', [])
            text = ast.get_source_segment(src, seg) if seg is not None else ''
        except Exception as exc:
            text = f'<source unavailable: {{exc}}>'
        pathlib.Path(f'/x/src_{{i}}.txt').write_text(text[:4000])
PY
{script_loop}
chmod -R a+rw /x
""")
    try:
        proc = subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
                               inst["docker_image"], "bash", "/x/run.sh"], capture_output=True, text=True,
                              timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return {"status": "TIMEOUT"}
    out = proc.stdout + proc.stderr
    if "APPLY_CANDIDATE_FAIL" in out:
        return {"status": "APPLY_FAIL", "binary_hunks_dropped": n_binary}
    res = {"status": "OK", "binary_hunks_dropped": n_binary, "test_patch_failures": out.count("TESTPATCH_FAIL"),
           "nodes": {}, "scripts": {}}
    for i, node in enumerate(nodes):
        o = tmp / f"output_{i}.txt"
        try:
            rc = int((tmp / f"return_{i}.txt").read_text())
        except (OSError, ValueError):
            rc = 99
        st, _detail = _junit_status(tmp / f"junit_{i}.xml", rc, o.read_text(errors="replace") if o.exists() else "")
        res["nodes"][node] = "TIMEOUT" if rc == 124 else st
        if keep_detail and st != "PASS":
            j, src = tmp / f"junit_{i}.xml", tmp / f"src_{i}.txt"
            res.setdefault("details", {})[node] = {"trace": _failure_trace(j) or _detail[-1500:],
                                                   "source": src.read_text(errors="replace") if src.exists() else ""}
    for j, name in enumerate(names):
        p = tmp / f"sout_{j}.txt"
        s = p.read_text(errors="replace") if p.exists() else ""
        res["scripts"][name] = ("RESOLVED" if "Issue resolved" in s else "REPRODUCED" if "Issue reproduced" in s
                                else "OTHER" if s.strip() else "NO_OUTPUT")
    subprocess.run(["rm", "-rf", str(tmp)])
    return res
