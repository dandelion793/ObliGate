"""M4 v2 execution (formalspec-paper/experiments/m4_decisive/M4V2_PLAN.md): per task, generate A4 and Agentless tests, run
the 16 balanced candidates, and run probes, all while the task's image is present. Resumable; budget- and disk-guarded.

Usage: python3 m4/run_v2.py <run dir> <task list json> --lane <name> [--workers 8]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import driver  # noqa: E402
import probes  # noqa: E402
import v1_task  # noqa: E402

driver.N_INCORRECT = 8  # balanced pool only; the checker and judge see these 16 candidates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks")
    ap.add_argument("--lane", required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    run = Path(a.run)
    spend = driver.Spend(run / f"spend_v2_{a.lane}.json")
    local_images = set(subprocess.run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"],
                                      capture_output=True, text=True).stdout.split())
    for iid in json.loads(Path(a.tasks).read_text()):
        td = run / "tasks" / iid
        if (td / "DONE_V2.json").exists():
            continue
        total = sum(json.loads(p.read_text())["usd"] for p in run.glob("spend*.json"))
        if total >= driver.BUDGET_USD:
            print(f"[stop] budget reached: ${total:.2f}", flush=True); break
        if shutil.disk_usage(driver.DATA_DISK).free / 1e9 < driver.MIN_FREE_GB:
            print("[stop] free disk below guard", flush=True); break
        print(f"[task] {iid}", flush=True)
        try:
            driver.process(iid, run, set(), spend, a.workers, lean=True)
            gen = probes.process(iid, run, 4)
            if not gen.get("spent"):  # tokens counted once, including on resume
                spend.add(gen["tokens"])
                (td / "probes" / "gen.json").write_text(json.dumps({**gen, "spent": True}))
            (td / "DONE_V2.json").write_text(json.dumps({"attempts": gen["attempts"]}))
            print(f"       done {gen['attempts']} spend ${spend.d['usd']:.2f}", flush=True)
        except Exception as e:  # record and continue; never hide
            td.mkdir(parents=True, exist_ok=True)
            (td / "ERROR_V2.txt").write_text(f"{type(e).__name__}: {e}")
            print(f"       ERROR {type(e).__name__}: {e}", flush=True)
        img = v1_task.load_task(iid)["docker_image"]
        if img not in local_images:  # we pulled it; free the disk again
            subprocess.run(["docker", "rmi", img], capture_output=True)


if __name__ == "__main__":
    main()
