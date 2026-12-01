"""Re-run dev probes with line tracing, to tell which probes reach changed code (plan: experiments/m4_probefilter/PLAN.md).

The probe functions are unchanged; only the appended harness differs. Lines are recorded inside probes, in function bodies of
files that some candidate changes. Module-level execution is ignored, because importing a module runs its `def` lines.

Usage: python3 m4/probe_trace.py <m4 run dir> <task list json> <out dir> [--workers 4]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import os  # noqa: E402
if os.environ.get("VERIFIED"):
    import verified_task  # noqa: E402
    verified_task.install()
import driver  # noqa: E402
import v1_task  # noqa: E402
from eval import BALANCED  # noqa: E402
from probes import HARNESS, run_probes  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402

driver.N_INCORRECT = 8
MARK = "# ---- harness (appended by m4/probes.py) ----"


def changed_lines(patch: str) -> dict[str, set[int]]:
    """New-file line numbers of added lines, per Python file."""
    out: dict[str, set[int]] = {}
    cur, ln = None, 0
    for line in strip_binary_hunks(patch)[0].splitlines():
        if line.startswith("+++ "):
            f = line[4:].strip()
            cur = f[2:] if f.startswith("b/") else None
            if cur and not cur.endswith(".py"):
                cur = None
        elif line.startswith("@@"):
            m = re.match(r"@@ -\S+ \+(\d+)", line)
            ln = int(m.group(1)) if m else 0
        elif cur is None or line.startswith("diff --git") or line.startswith("--- "):
            continue
        elif line.startswith("+"):
            out.setdefault(cur, set()).add(ln); ln += 1
        elif not line.startswith("-"):
            ln += 1
    return out


def traced_script(script: str, files: list[str]) -> str:
    h = HARNESS.replace('    _names = sorted(', f'''    _T = {files!r}
    _H = set()

    def _rel(fn):
        for root in ("/app/", "/testbed/"):
            if fn.startswith(root):
                return fn[len(root):]

    def _tr(frame, event, arg):
        rel = _rel(frame.f_code.co_filename)
        if rel not in _T or frame.f_code.co_name == "<module>":
            return None

        def _line(fr, ev, a):
            if ev == "line":
                _H.add(rel + ":" + str(fr.f_lineno))
            return _line
        _H.add(rel + ":" + str(frame.f_lineno))
        return _line
    _names = sorted(''')
    h = h.replace("        _signal.alarm(20)\n", "        _H.clear()\n        _signal.alarm(20)\n        _sys.settrace(_tr)\n")
    h = h.replace("            _signal.alarm(0)\n", "            _sys.settrace(None)\n            _signal.alarm(0)\n")
    h = h.replace('{"id": _n, "tag": _tag, "out": _out}', '{"id": _n, "tag": _tag, "out": _out, "trace": sorted(_H)[:400]}')
    return script.split(MARK)[0].rstrip() + "\n\n\n" + MARK + h.split(MARK, 1)[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    def present(img):  # per-image check; listing all images hangs on this shared host
        return subprocess.run(["docker", "image", "inspect", img], capture_output=True, timeout=120).returncode == 0
    for iid in json.loads(Path(a.tasks).read_text()):
        f = out / f"{iid}.jsonl"
        if f.exists():
            continue
        if shutil.disk_usage(driver.DATA_DISK).free / 1e9 < driver.MIN_FREE_GB:
            print("[stop] disk", flush=True); break
        print(f"[task] {iid}", flush=True)
        had = present(v1_task.load_task(iid)["docker_image"])
        try:
            inst = v1_task.load_task(iid)
            cands = {c["cid"]: c["patch"] for c in driver.sample_candidates(iid, run) if c["cid"] in BALANCED}
            ch = {c: changed_lines(p) for c, p in cands.items()}
            files = sorted({x for d in ch.values() for x in d})
            script = traced_script((run / "tasks" / iid / "probes" / "probe_m4.py").read_text(), files)
            names = list(cands)
            with ThreadPoolExecutor(a.workers) as ex:
                parts = list(ex.map(lambda chunk: run_probes(inst, {n: cands[n] for n in chunk}, script),
                                    [names[i::a.workers] for i in range(a.workers)]))
            res = {k: v for p in parts for k, v in p.items()}
            with f.open("w") as fh:
                for c, r in res.items():
                    fh.write(json.dumps({"cid": c, **r, "changed": {k: sorted(v) for k, v in ch[c].items()}}) + "\n")
        except Exception as e:  # record and continue; never hide
            print(f"       ERROR {type(e).__name__}: {e}", flush=True)
        img = v1_task.load_task(iid)["docker_image"]
        if not had:  # we pulled it; free the disk again
            subprocess.run(["docker", "rmi", img], capture_output=True)


if __name__ == "__main__":
    main()
