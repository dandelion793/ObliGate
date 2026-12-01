"""Write DeepSWE candidate pools and probe contexts into a run dir (plan: experiments/v3_deepswe/PLAN.md).
Usage: python3 m4/deepswe_setup.py <run dir>
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import deepswe_task  # noqa: E402
deepswe_task.install()
import gen_repro  # noqa: E402
import run_pipeline as rp  # noqa: E402

CACHE = Path(__file__).resolve().parents[2] / "FormalSWE" / "repo_cache"
POOLS = "/ARTIFACT/datasets/deepswe_fresh/candidates_all.json"


def main():
    run = Path(sys.argv[1]); pools = json.load(open(POOLS))
    tasks = sorted(deepswe_task._rows())
    (run / "candidates").mkdir(parents=True, exist_ok=True)
    (run / "tasks.json").write_text(json.dumps(tasks, indent=1))
    rp._reset_token_usage()
    for iid in tasks:
        cf = run / "candidates" / f"{iid}.json"
        if not cf.exists():
            cf.write_text(json.dumps(pools[iid]))
        rj = run / "tasks" / iid / "A4" / "repro.json"
        if rj.exists():
            continue
        inst = deepswe_task.load_task(iid)
        cache = CACHE / inst["repo"].replace("/", "__")
        if not cache.exists():
            subprocess.run(["git", "clone", "-q", f"https://github.com/{inst['repo']}.git", str(cache)], check=True)
        repo = rp._clone_at(inst["repo"], inst["base_commit"])
        try:
            src, tst = gen_repro._rank_files(repo, gen_repro._keywords(inst))
            locs = gen_repro._symbol_locations(repo, inst)
            ctx = gen_repro._pick_context(inst, src, tst, locs)
        finally:
            subprocess.run(["rm", "-rf", str(repo)])
        rj.parent.mkdir(parents=True, exist_ok=True)
        rj.write_text(json.dumps({"context": ctx, "symbol_locations": locs}))
        print("[ctx]", iid, ctx.get("source_files"), flush=True)
    print("tokens", dict(rp._TOKEN_USAGE))


if __name__ == "__main__":
    main()
