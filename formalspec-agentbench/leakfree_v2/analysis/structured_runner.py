"""A common, diagnostic-preserving runner for verifier experiments.

This module deliberately keeps infrastructure outcomes separate from behavioural
test failures.  A caller may score only ``PASS`` and ``ASSERTION_FAIL``; every
other outcome makes the relevant suite abstain instead of becoming a synthetic
test failure.  It is evaluation code, never imported by the repair pipeline.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


BEHAVIOURAL = {"PASS", "ASSERTION_FAIL"}
INFRASTRUCTURE = {"COLLECTION_ERROR", "TEST_ERROR", "SKIP", "TIMEOUT", "RUNNER_ERROR"}


def _junit_status(path: Path, exit_code: int, output: str) -> tuple[str, str]:
    """Classify exactly one node's JUnit result without treating errors as failures."""
    if not path.exists():
        if "collected 0 items" in output or "ERROR collecting" in output:
            return "COLLECTION_ERROR", output[-1000:]
        return "RUNNER_ERROR", output[-1000:]
    try:
        cases = list(ET.parse(path).iter("testcase"))
    except (ET.ParseError, OSError) as exc:
        return "RUNNER_ERROR", f"invalid junit: {exc}; {output[-700:]}"
    if len(cases) != 1:
        return "COLLECTION_ERROR", f"expected one testcase, got {len(cases)}; {output[-700:]}"
    tc = cases[0]
    skipped = tc.find("skipped")
    failure = tc.find("failure")
    error = tc.find("error")
    if skipped is not None:
        return "SKIP", (skipped.get("message") or skipped.text or "")[-1000:]
    if failure is not None:
        return "ASSERTION_FAIL", (failure.get("message") or failure.text or "")[-1000:]
    if error is not None:
        return "TEST_ERROR", (error.get("message") or error.text or "")[-1000:]
    return ("PASS", "") if exit_code == 0 else ("RUNNER_ERROR", output[-1000:])


def run_nodes(*, image: str, repo: str, base_commit: str, env: dict[str, str],
              repro_patch: str, candidate_patch: str, nodes: list[str], timeout_s: int = 1200) -> dict:
    """Execute node IDs in one isolated container and return one structured result each.

    The test files are introduced only through ``repro_patch``.  Patch-application
    failure is returned explicitly for every node and cannot silently obtain score 0.
    """
    tmp = Path(tempfile.mkdtemp(prefix="obligate_runner_"))
    (tmp / "repro.patch").write_text(repro_patch)
    (tmp / "candidate.patch").write_text(candidate_patch)
    (tmp / "nodes.json").write_text(json.dumps(nodes))
    exports = "\n".join(f"export {k}={json.dumps(str(v))}" for k, v in env.items())
    script = f"""set +e
{exports}
cd /app 2>/dev/null || cd /testbed || exit 97
git reset -q --hard {base_commit} && git clean -fdq
git apply /x/repro.patch
REPRO_RC=$?
if [ $REPRO_RC -ne 0 ]; then echo APPLY_REPRO_FAIL; exit 96; fi
if [ -s /x/candidate.patch ]; then git apply /x/candidate.patch || git apply --3way /x/candidate.patch; fi
PATCH_RC=$?
if [ $PATCH_RC -ne 0 ]; then echo APPLY_CANDIDATE_FAIL; exit 95; fi
python3 - <<'PY'
import json, pathlib, subprocess
nodes = json.load(open('/x/nodes.json'))
for i, node in enumerate(nodes):
    junit = f'/x/junit_{{i}}.xml'
    output = f'/x/output_{{i}}.txt'
    with open(output, 'w') as fh:
        rc = subprocess.call(['python3', '-m', 'pytest', '-p', 'no:cacheprovider', '-q', '--tb=short', '--junitxml', junit, node], stdout=fh, stderr=subprocess.STDOUT)
    pathlib.Path(f'/x/return_{{i}}.txt').write_text(str(rc))
PY
chmod -R a+rw /x
"""
    (tmp / "run.sh").write_text(script)
    try:
        proc = subprocess.run(
            ["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
             image, "bash", "/x/run.sh"], capture_output=True, text=True, timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return {"suite_status": "TIMEOUT", "nodes": {n: {"status": "TIMEOUT", "detail": "container timeout"} for n in nodes}}
    combined = proc.stdout + proc.stderr
    if "APPLY_REPRO_FAIL" in combined or "APPLY_CANDIDATE_FAIL" in combined:
        reason = "REPRO_PATCH_APPLY_FAIL" if "APPLY_REPRO_FAIL" in combined else "PATCH_APPLY_FAIL"
        return {"suite_status": reason, "nodes": {n: {"status": reason, "detail": combined[-1000:]} for n in nodes}}
    outcomes = {}
    for i, node in enumerate(nodes):
        output_path, rc_path = tmp / f"output_{i}.txt", tmp / f"return_{i}.txt"
        output = output_path.read_text(errors="replace") if output_path.exists() else combined
        try:
            rc = int(rc_path.read_text())
        except (OSError, ValueError):
            rc = 99
        status, detail = _junit_status(tmp / f"junit_{i}.xml", rc, output)
        outcomes[node] = {"status": status, "detail": detail}
    suite_status = "OK" if all(v["status"] in BEHAVIOURAL for v in outcomes.values()) else "ABSTAIN"
    return {"suite_status": suite_status, "nodes": outcomes, "container_returncode": proc.returncode}
