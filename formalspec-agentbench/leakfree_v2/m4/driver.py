"""M4 driver (pre-registered plan: formalspec-paper/experiments/m4_decisive/PLAN.md).

Per task: generate every arm's tests, sample candidates from SWEPatchTest (seed 0), and run each
candidate once with all arms' tests. Resumable, budget- and disk-guarded.

Usage: python3 m4/driver.py --out <exp dir> [--limit N] [--workers 8]
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import gen_repro  # noqa: E402
import v1_task  # noqa: E402
import agentless_gen  # noqa: E402
from runner import run_candidate  # noqa: E402

SPT = Path("/ARTIFACT/datasets/swepatchtest/swepatchtest_v2.jsonl")
PRICE_IN, PRICE_OUT = 0.40e-6, 1.20e-6  # USD per token (upper estimate; see PLAN.md)
N_CORRECT, N_INCORRECT = 8, 14
MIN_FREE_GB, BUDGET_USD = 30, 35.0
DATA_DISK = "/mnt/hdd"  # Docker data root (/mnt/hdd/docker-data) is on this disk, not on /


def free_gb() -> float:
    return shutil.disk_usage(DATA_DISK).free / 1e9


def extract_candidates(tasks: list[str], out: Path) -> None:
    want = set(tasks)
    d = out / "candidates"
    if d.exists() and len(list(d.glob("*.json"))) == len(want):
        return
    d.mkdir(parents=True, exist_ok=True)
    with SPT.open() as fh:
        for line in fh:
            if not any(t in line[:400] for t in want):  # cheap prefilter on the leading fields
                continue
            r = json.loads(line)
            if r["instance_id"] in want:
                dedup = lambda xs: list(dict.fromkeys(x for x in xs if x.strip()))
                (d / f"{r['instance_id']}.json").write_text(json.dumps(
                    {"correct": dedup(r["correct_patches"]), "incorrect": dedup(r["incorrect_patches"])}))


def sample_candidates(iid: str, out: Path) -> list[dict]:
    pools = json.loads((out / "candidates" / f"{iid}.json").read_text())
    rng = random.Random(f"{iid}-seed0")
    c, w = pools["correct"][:], pools["incorrect"][:]
    rng.shuffle(c); rng.shuffle(w)
    return ([{"cid": f"c{i}", "label": 1, "patch": p} for i, p in enumerate(c[:N_CORRECT])] +
            [{"cid": f"w{i}", "label": 0, "patch": p} for i, p in enumerate(w[:N_INCORRECT])])


class Spend:
    def __init__(self, path: Path):
        self.path = path
        self.d = json.loads(path.read_text()) if path.exists() else {"prompt": 0, "completion": 0, "usd": 0.0}

    def add(self, usage: dict) -> None:
        self.d["prompt"] += usage.get("prompt_tokens", 0)
        self.d["completion"] += usage.get("completion_tokens", 0)
        self.d["usd"] = round(self.d["prompt"] * PRICE_IN + self.d["completion"] * PRICE_OUT, 4)
        self.path.write_text(json.dumps(self.d))


def gen_obligate(inst: dict, d: Path, spend: Spend, **kw) -> dict:
    j = d / "repro.json"
    if j.exists():
        return json.loads(j.read_text())
    rp._reset_token_usage()
    rec = gen_repro.generate(inst, d, **kw)
    rec["tokens"] = dict(rp._TOKEN_USAGE)
    spend.add(rec["tokens"])
    j.write_text(json.dumps(rec, indent=2))
    return rec


def gen_agentless(inst: dict, d: Path, spend: Spend) -> dict:
    j = d / "agentless.json"
    if j.exists():
        rec = json.loads(j.read_text()); rec["codes"] = json.loads((d / "samples.json").read_text())
        return rec
    rec = agentless_gen.generate(inst, v1_task.instruction_text(inst), d, n_samples=40)
    spend.add(rec["tokens"])
    return rec


def process(iid: str, out: Path, stability: set[str], spend: Spend, workers: int, lean: bool = False) -> dict:
    td = out / "tasks" / iid
    td.mkdir(parents=True, exist_ok=True)
    inst = v1_task.load_task(iid)
    t0 = time.time()
    gens = {"A4": gen_obligate(inst, td / "A4", spend, test_name="test_obligate_m4.py")}
    if not lean:  # M4 v2 runs A4 and A2 only
        gens["A6a_nogr"] = gen_obligate(inst, td / "A6a_nogr", spend, test_name="test_obligate_nogr_m4.py",
                                        grounding=False, compute_regression=False)
    al = {"main": gen_agentless(inst, td / "agentless", spend)}
    if iid in stability:
        for k in (2, 3):
            gens[f"A4_s{k}"] = gen_obligate(inst, td / f"A4_s{k}", spend, test_name=f"test_obligate_s{k}_m4.py",
                                            compute_regression=False)
            al[f"s{k}"] = gen_agentless(inst, td / f"agentless_s{k}", spend)
    t_gen = time.time() - t0

    nodes, patches = [], []
    for g in gens.values():
        if g.get("fail_on_base") or g.get("wrong_reason"):
            patches.append(Path(g["patch_path"]).read_text())
            nodes += g.get("fail_on_base", []) + g.get("wrong_reason", [])
    nodes += gens["A4"].get("regression_tests_unfiltered", [])
    nodes = list(dict.fromkeys(nodes))
    scripts = {}
    for name, rec in al.items():
        for arm, idx in rec["selected_index"].items():
            if idx is not None:
                scripts[f"{arm}_{name}"] = rec["codes"][idx]

    cands = sample_candidates(iid, out)
    res_path = td / "candidates.jsonl"
    done = {json.loads(l)["cid"] for l in res_path.open()} if res_path.exists() else set()
    todo = [c for c in cands if c["cid"] not in done]

    def run_one(c):
        t = time.time()
        r = run_candidate(inst, c["patch"], patches, nodes, scripts)
        return {"cid": c["cid"], "label": c["label"], "seconds": round(time.time() - t, 1), **r}
    with ThreadPoolExecutor(workers) as ex:
        for row in ex.map(run_one, todo):
            with res_path.open("a") as f:
                f.write(json.dumps(row) + "\n")
    summary = {"instance_id": iid, "n_candidates": len(cands), "n_nodes": len(nodes), "n_scripts": len(scripts),
               "gen_seconds": round(t_gen, 1), "total_seconds": round(time.time() - t0, 1), "spend_usd": spend.d["usd"]}
    (td / "DONE.json").write_text(json.dumps(summary))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--only", default="", help="comma-separated instance ids (smoke test)")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    a = ap.parse_args()
    out = Path(a.out)
    plan_dir = Path("/ARTIFACT/formalspec-paper/experiments/m4_decisive")
    tasks = json.loads((plan_dir / "tasks.json").read_text())
    if a.only:
        tasks = [t for t in tasks if t in a.only.split(",")]
    elif a.limit:
        tasks = tasks[:a.limit]
    tasks = [t for i, t in enumerate(tasks) if i % a.nshards == a.shard]
    rng = random.Random(1)  # stability subset: 10 tasks per repository (PLAN.md)
    all_tasks = json.loads((plan_dir / "tasks.json").read_text())
    stability = set()
    for repo in ("ansible__ansible", "internetarchive__openlibrary", "qutebrowser__qutebrowser"):
        pool = sorted(t for t in all_tasks if repo in t)
        stability |= set(rng.sample(pool, 10))
    (out).mkdir(parents=True, exist_ok=True)
    (out / "stability_subset.json").write_text(json.dumps(sorted(stability)))
    extract_candidates(json.loads((plan_dir / "tasks.json").read_text()) if not a.only else tasks, out)
    spend = Spend(out / f"spend_shard{a.shard}.json")

    def total_spend() -> float:  # budget is global across shards
        return sum(json.loads(p.read_text())["usd"] for p in out.glob("spend*.json"))
    local_images = set(subprocess.run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"],
                                      capture_output=True, text=True).stdout.split())
    for iid in tasks:
        if (out / "tasks" / iid / "DONE.json").exists():
            continue
        if total_spend() >= BUDGET_USD:
            print(f"[stop] budget reached: ${total_spend():.2f}", flush=True); break
        if free_gb() < MIN_FREE_GB:
            print(f"[stop] free disk {free_gb():.0f} GB < {MIN_FREE_GB} GB", flush=True); break
        print(f"[task] {iid}", flush=True)
        try:
            s = process(iid, out, stability, spend, a.workers)
            print(f"       done {s}", flush=True)
        except Exception as e:  # record and continue; never hide
            (out / "tasks" / iid).mkdir(parents=True, exist_ok=True)
            (out / "tasks" / iid / "ERROR.txt").write_text(f"{type(e).__name__}: {e}")
            print(f"       ERROR {type(e).__name__}: {e}", flush=True)
        img = v1_task.load_task(iid)["docker_image"]
        if img not in local_images:  # we pulled it; free the disk again
            subprocess.run(["docker", "rmi", img], capture_output=True)


if __name__ == "__main__":
    main()
