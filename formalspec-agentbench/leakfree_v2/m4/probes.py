"""Stage A of ObliGate v2 (formalspec-paper/experiments/m4_decisive/METHOD_V2.md): behaviour probes.

A probe is an observation, not a test: it calls the project's public API on one input and returns what it
observes (return value, raised exception, resulting state). Each probe is tagged with the obligation it
exercises (O01, ...) or PRESERVE (existing behaviour the change request does not ask to change). One probe
script per task is run on the base commit (twice, to drop nondeterministic probes) and on every candidate.
No hidden data: task text, base-commit source, and candidate patches only.

Usage: python3 m4/probes.py <run dir> <task list json> [--workers 8]
Output per task: run/tasks/<iid>/probes/{probe_m4.py, gen.json, base.json, cands.jsonl}
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import gen_repro  # noqa: E402
import v1_task  # noqa: E402
from driver import sample_candidates, MIN_FREE_GB, DATA_DISK  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402

PROBE_FILE = "probe_m4.py"

PROMPT = """Write behaviour PROBES for the change request below. A probe observes; it never asserts.
Several different patches will be applied to the repository and every probe is run on each of them, so that
patches which behave differently can be told apart. Probes are also run on the unchanged code.

# Change request
{task}

# Requirement ledger
{ledger}

# Where named identifiers are defined at the current commit
{locs}

# Relevant source (current, unchanged code)
{sources}

Write a Python module with 12-20 functions named `probe_<n>_<short_name>()`, each taking no arguments:
- Each function exercises ONE concrete input/scenario through the project's public API (the functions,
  classes, CLI entry points, or interfaces named in the change request) and RETURNS what it observes:
  return values, resulting object state, or outputs captured into a string. Return plain data
  (str/int/float/bool/None/list/dict/tuple); convert objects to their relevant public attributes.
- Start each docstring with the obligation ID it exercises (`O03: ...`), or `PRESERVE: ...` for existing
  behaviour next to the change that the request does not ask to change (write 3-5 PRESERVE probes).
- Cover every obligation, preferring edge cases where implementations are likely to differ
  (empty/None inputs, nested values, error paths, boundary values, interactions between requirements).
- Do NOT catch exceptions: a raised exception is itself an observation and is recorded by the harness.
- Import project names inside each function (names from the New Interfaces section may not exist yet).
- Deterministic only: no randomness, time, network, sleeping, absolute temp paths, or object ids in returns.
  Use only the standard library and the project's own modules. No pytest.
{feedback}Reply with the module in one ```python block and nothing else."""

HARNESS = r'''

# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
'''


def run_probes(inst: dict, patches: dict[str, str], script: str, timeout_s: int = 3600) -> dict[str, dict]:
    """Run the probe module once per patch (empty patch = base), sequentially inside ONE container, resetting the
    repository between patches. Batching keeps the container count low on the shared, I/O-bound host."""
    tmp = Path(tempfile.mkdtemp(prefix="m4probe_"))
    names = list(patches)
    for i, name in enumerate(names):
        (tmp / f"p{i}.patch").write_text(strip_binary_hunks(patches[name])[0])
    (tmp / PROBE_FILE).write_text(script)
    exports = "".join(f"export {k}={json.dumps(str(v))}\n" for k, v in inst.get("test_env", {}).items())
    xvfb = "Xvfb :99 -screen 0 1024x768x24 &>/dev/null & sleep 1; export DISPLAY=:99\n" \
        if "qutebrowser" in inst["instance_id"] else ""
    (tmp / "run.sh").write_text(f"""set +e
{exports}{xvfb}cd /app 2>/dev/null || cd /testbed || exit 97
for i in $(seq 0 {len(names) - 1}); do
  git reset -q --hard {inst['base_commit']} && git clean -fdq
  if [ -s /x/p$i.patch ]; then git apply /x/p$i.patch 2>/dev/null || git apply --3way /x/p$i.patch 2>/dev/null || patch --batch --fuzz=3 -p1 -i /x/p$i.patch >/dev/null 2>&1 || {{ echo APPLY_CANDIDATE_FAIL > /x/out_$i.txt; continue; }}; fi
  cp /x/{PROBE_FILE} ./{PROBE_FILE}
  timeout 300 python3 {PROBE_FILE} > /x/out_$i.txt 2>&1 < /dev/null
  echo "rc=$?" >> /x/out_$i.txt
done
chmod -R a+rw /x
""")
    try:
        subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
                        inst["docker_image"], "bash", "/x/run.sh"], capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        pass  # patches that finished keep their output; the rest are TIMEOUT
    res = {}
    for i, name in enumerate(names):
        f = tmp / f"out_{i}.txt"
        raw = f.read_text(errors="replace") if f.exists() else None
        if raw is None or ("rc=" not in raw and "APPLY_CANDIDATE_FAIL" not in raw):
            res[name] = {"status": "TIMEOUT"}; continue
        if raw.startswith("APPLY_CANDIDATE_FAIL"):
            res[name] = {"status": "APPLY_FAIL"}; continue
        obs = {}
        for line in raw.splitlines():
            if line.startswith("@@PROBE "):
                try:
                    d = json.loads(line[8:]); obs[d["id"]] = {k: d[k] for k in ("tag", "out", "trace") if k in d}
                except json.JSONDecodeError:
                    pass
        res[name] = {"status": "OK" if obs else "NO_OUTPUT", "obs": obs, "tail": "" if obs else raw[-2000:]}
    shutil.rmtree(tmp, ignore_errors=True)
    return res


def generate(inst: dict, g: dict, repo_path: Path, feedback: str = "") -> str:
    def read(p: str, n: int = 400) -> str:
        f = repo_path / p
        return "\n".join(f.read_text(errors="replace").splitlines()[:n]) if f.is_file() else "(missing)"
    ctx = g.get("context") or {}
    sources = "\n\n".join(f"### {p}\n```python\n{read(p)}\n```" for p in ctx.get("source_files", [])[:4])
    obligations = gen_repro._obligations(inst["requirements"])
    msg = PROMPT.format(task=v1_task.instruction_text(inst),
                        ledger="\n".join(f"- {o['id']}: {o['text']}" for o in obligations) or "(none)",
                        locs="\n".join(g.get("symbol_locations") or []) or "(none found)", sources=sources,
                        feedback=("# Feedback from the previous attempt\n" + feedback + "\n") if feedback else "")
    out = rp._call_llm([{"role": "user", "content": msg}], temperature=0.2, max_tokens=6000)
    m = re.search(r"```python\s*(.*?)```", out, re.S)
    return (m.group(1) if m else out).strip() + "\n" + HARNESS


def process(iid: str, run: Path, workers: int) -> dict:
    td = run / "tasks" / iid
    pd = td / "probes"; pd.mkdir(exist_ok=True)
    inst = v1_task.load_task(iid)
    g = json.loads((td / "A4" / "repro.json").read_text())
    if not (pd / "gen.json").exists():
        rp._reset_token_usage()
        repo_path = rp._clone_at(inst["repo"], inst["base_commit"])
        feedback, attempts = "", []
        for attempt in (1, 2):
            script = generate(inst, g, repo_path, feedback)
            b = run_probes(inst, {"base": ""}, script)["base"]
            attempts.append({"attempt": attempt, "status": b["status"], "n_obs": len(b.get("obs", {}))})
            if b["status"] == "OK":
                break
            feedback = f"The module produced no observations on the unchanged code. Output tail:\n{b.get('tail', '')[-2000:]}"
        subprocess.run(["rm", "-rf", str(repo_path)])
        (pd / PROBE_FILE).write_text(script)
        (pd / "gen.json").write_text(json.dumps({"attempts": attempts, "tokens": dict(rp._TOKEN_USAGE)}))
    script = (pd / PROBE_FILE).read_text()
    out = pd / "cands.jsonl"
    done = {json.loads(l)["cid"] for l in out.open()} if out.exists() else set()
    cands = {c["cid"]: c for c in sample_candidates(iid, run) if c["cid"] not in done}
    jobs = {cid: c["patch"] for cid, c in cands.items()}
    if not (pd / "base.json").exists():
        jobs = {"base1": "", "base2": "", **jobs}
    names = list(jobs)
    chunks = [names[i::workers] for i in range(min(workers, len(names)))]

    def one(chunk):
        return run_probes(inst, {n: jobs[n] for n in chunk}, script)
    results = {}
    with ThreadPoolExecutor(max(1, len(chunks))) as ex:
        for r in ex.map(one, chunks):
            results.update(r)
    if "base1" in results:
        (pd / "base.json").write_text(json.dumps([results.pop("base1"), results.pop("base2")]))
    with out.open("a") as fh:
        for cid, r in results.items():
            fh.write(json.dumps({"cid": cid, "label": cands[cid]["label"], **r}) + "\n")
    return json.loads((pd / "gen.json").read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks")
    ap.add_argument("--workers", type=int, default=4, help="containers per task")
    a = ap.parse_args()
    run = Path(a.run)
    def present(img):  # per-image check; listing every image can hang on this shared host
        return subprocess.run(["docker", "image", "inspect", img], capture_output=True, timeout=120).returncode == 0
    spend_path = run / f"spend_dev_probes_{Path(a.tasks).stem}.json"  # counted in the global $35 cap
    for iid in json.loads(Path(a.tasks).read_text()):
        if shutil.disk_usage(DATA_DISK).free / 1e9 < MIN_FREE_GB:
            print("[stop] disk", flush=True); break
        print(f"[task] {iid}", flush=True)
        had_image = present(v1_task.load_task(iid)["docker_image"])
        try:
            gen = process(iid, run, a.workers)
            print(f"       {gen['attempts']}", flush=True)
        except Exception as e:  # record and continue; never hide
            (run / "tasks" / iid / "probes" / "ERROR.txt").write_text(f"{type(e).__name__}: {e}")
            print(f"       ERROR {type(e).__name__}: {e}", flush=True)
        tot = {"prompt": 0, "completion": 0}
        for p in (run / "tasks").glob("*/probes/gen.json"):
            if p.parent.parent.name in json.loads(Path(a.tasks).read_text()):
                t = json.loads(p.read_text())["tokens"]
                tot["prompt"] += t.get("prompt_tokens", 0); tot["completion"] += t.get("completion_tokens", 0)
        tot["usd"] = round(tot["prompt"] * 0.40e-6 + tot["completion"] * 1.20e-6, 4)
        spend_path.write_text(json.dumps(tot))
        if not had_image:  # we pulled it; free the disk again
            subprocess.run(["docker", "rmi", v1_task.load_task(iid)["docker_image"]], capture_output=True)


if __name__ == "__main__":
    main()
