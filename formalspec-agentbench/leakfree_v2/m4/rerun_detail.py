"""Re-run dev-set candidates to collect failure traces for requirement-level adjudication (M4 v2, dev only).

The pre-registered run kept only node outcomes. This re-runs, for each development task, the balanced-pool
candidates that failed at least one scored A4 node (obligation or filtered regression test), with only those
nodes and with keep_detail=True. Output: run/tasks/<iid>/detail_dev.jsonl (new file; candidates.jsonl untouched).

Usage: python3 m4/rerun_detail.py <run dir> <task list json> [--workers 8]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import v1_task  # noqa: E402
from driver import sample_candidates, MIN_FREE_GB, DATA_DISK  # noqa: E402
from eval import FAIL, BALANCED  # noqa: E402
from runner import run_candidate  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    run = Path(a.run)
    local_images = set(subprocess.run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"],
                                      capture_output=True, text=True).stdout.split())
    for iid in json.loads(Path(a.tasks).read_text()):
        td = run / "tasks" / iid
        out = td / "detail_dev.jsonl"
        if shutil.disk_usage(DATA_DISK).free / 1e9 < MIN_FREE_GB:
            print("[stop] disk", flush=True); break
        g = json.loads((td / "A4" / "repro.json").read_text())
        nodes = list(dict.fromkeys(g.get("fail_on_base", []) + g.get("regression_tests", [])))
        orig = {r["cid"]: r for r in map(json.loads, (td / "candidates.jsonl").open())}
        need = [c for c in BALANCED if orig.get(c, {}).get("status") == "OK"
                and any(orig[c]["nodes"].get(n) in FAIL for n in nodes)]
        done = {json.loads(l)["cid"] for l in out.open()} if out.exists() else set()
        patches = {c["cid"]: c["patch"] for c in sample_candidates(iid, run)}
        todo = [c for c in need if c not in done]
        print(f"[task] {iid} rerun {len(todo)}/{len(need)}", flush=True)
        if not todo:
            continue
        inst = v1_task.load_task(iid)
        tp = [Path(g["patch_path"]).read_text()] if g.get("fail_on_base") else []

        def one(cid):
            return {"cid": cid, "label": orig[cid]["label"],
                    **run_candidate(inst, patches[cid], tp, nodes, {}, keep_detail=True)}
        with ThreadPoolExecutor(a.workers) as ex, out.open("a") as fh:
            for row in ex.map(one, todo):
                fh.write(json.dumps(row) + "\n"); fh.flush()
        if inst["docker_image"] not in local_images:  # we pulled it; free the disk again
            subprocess.run(["docker", "rmi", inst["docker_image"]], capture_output=True)


if __name__ == "__main__":
    main()
