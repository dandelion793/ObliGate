"""Build the TestGRAD N=4 candidate pools for contested Verified tasks, plus code context (experiments/m5_verified/PLAN.md).

Usage: python3 m4/verified_setup.py <data dir> <run dir>
<data dir> holds the four submissions' results.json and contested.json. Patches come from the public
swe-bench-submissions bucket. Writes run/candidates/<iid>.json (correct/incorrect lists, as SWEPatchTest pools)
and run/tasks/<iid>/A4/repro.json (context only; no requirement tests are generated). Agent identity is kept in
<data dir>/provenance.json and is read by no scorer.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import gen_repro  # noqa: E402
import run_pipeline as rp  # noqa: E402
import verified_task  # noqa: E402

AGENTS = ["20251215_livesweagent_claude-opus-4-5", "20251205_sonar-foundation-agent_claude-opus-4-5",
          "20251127_openhands_claude-opus-4-5", "20250928_trae_doubao_seed_code"]
if os.environ.get("VERIFIED_AGENTS"):  # v3 frozen confirmation: a different candidate pool
    AGENTS = os.environ["VERIFIED_AGENTS"].split(",")
S3 = "https://swe-bench-submissions.s3.amazonaws.com/verified/{a}/logs/{i}/patch.diff"
CACHE = Path(__file__).resolve().parents[2] / "FormalSWE" / "repo_cache"


def main():
    data, run = Path(sys.argv[1]), Path(sys.argv[2])
    res = {a: set(json.loads((data / a / "results.json").read_text())["resolved"]) for a in AGENTS}
    prov = {}
    for iid in json.loads((data / "contested.json").read_text())[:int(sys.argv[3]) if len(sys.argv) > 3 else None]:
        cf = run / "candidates" / f"{iid}.json"
        if not cf.exists():
            pools, prov[iid] = {"correct": [], "incorrect": []}, []
            for a in AGENTS:
                lab = iid in res[a]
                try:
                    patch = urllib.request.urlopen(S3.format(a=a, i=iid), timeout=60).read().decode("utf-8", "replace")
                except urllib.error.HTTPError as e:  # no patch published: the agent produced none, so it is unresolved
                    if e.code != 404 or lab:
                        raise
                    patch = ""
                pools["correct" if lab else "incorrect"].append(patch)
                prov[iid].append({"agent": a, "resolved": lab, "empty": not patch.strip()})
            cf.parent.mkdir(parents=True, exist_ok=True); cf.write_text(json.dumps(pools))
        rj = run / "tasks" / iid / "A4" / "repro.json"
        if rj.exists():
            continue
        inst = verified_task.load_task(iid)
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
    old = json.loads((data / "provenance.json").read_text()) if (data / "provenance.json").exists() else {}
    (data / "provenance.json").write_text(json.dumps({**old, **prov}, indent=1))


if __name__ == "__main__":
    main()
