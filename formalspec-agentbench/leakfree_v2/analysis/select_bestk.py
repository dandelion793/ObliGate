"""EVALUATION: verifier-based Best@k selection over agent candidates.

For each sample job (harbor dir with instance_*/agent/model.patch), score every candidate with the
leak-free verifier (verifier_signal.run, cached per job). Official correctness comes from the
job's fresh-image re-grade (<job>-regrade). Reports pass@1 (mean over samples), oracle pass@k, and
Best@k under several selection signals, plus each signal's AUC over all candidates.

Usage: python3 select_bestk.py <experiment dir> <job1> [<job2> ...]   (jobs under <exp>/baseline/harbor_jobs)
"""
import glob, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verifier_signal
import obligate_d


def official(job_dir: Path) -> dict:
    out = {}
    for rj in glob.glob(str(job_dir / "instance_*" / "result.json")):
        r = json.load(open(rj))
        out[r["task_name"].split("/")[-1]] = ((r.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    return out


def auc(pos: list, neg: list) -> float | None:
    if not pos or not neg:
        return None
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


SIGNALS = {
    "regression only": lambda c: None if c.get("regr_total") is None else
    (c["regr_pass"] / c["regr_total"] if c["regr_total"] else 0.0),
    "obligation tests only": lambda c: None if not c.get("repro_total") else c["repro_pass"] / c["repro_total"],
    "obligation + regression (ours)": lambda c: (
        c["repro_pass"] / c["repro_total"] + 0.5 * c["regr_pass"] / c["regr_total"]
        if c.get("repro_total") and c.get("regr_total") is not None and c.get("regr_total") else
        (c["repro_pass"] / c["repro_total"] if c.get("repro_total") and c.get("regr_total") == 0 else None)),
}


def main():
    exp = Path(sys.argv[1])
    jobs = sys.argv[2:]
    cands: dict[str, list[dict]] = {}
    for k, job in enumerate(jobs):
        jd = exp / "baseline" / "harbor_jobs" / job
        cache = exp / f"verifier_signal_{job}.jsonl"
        if cache.exists() and cache.stat().st_size:
            rows = [json.loads(l) for l in open(cache) if l.startswith("{")]
        else:
            rows = verifier_signal.run(exp, jd)
            cache.write_text("".join(json.dumps(r) + "\n" for r in rows))
        off = official(exp / "baseline" / "harbor_jobs" / f"{job}-regrade")
        for r in rows:
            r["sample"] = k
            r["resolved"] = off.get(r["instance_id"]) == 1.0
            cands.setdefault(r["instance_id"], []).append(r)

    tasks = sorted(cands)
    n = len(tasks)
    p1 = sum(sum(c["resolved"] for c in cands[t]) / len(cands[t]) for t in tasks)
    oracle = sum(any(c["resolved"] for c in cands[t]) for t in tasks)
    report = {"n_tasks": n, "k": len(jobs), "n_candidates": sum(len(v) for v in cands.values()),
              "n_resolved_candidates": sum(c["resolved"] for v in cands.values() for c in v),
              "pass@1 (mean) = random selection": round(p1, 2), "oracle pass@k": oracle,
              "first sample": sum(next(c for c in cands[t] if c["sample"] == 0)["resolved"] for t in tasks),
              "selection": {}, "selection_covered_tasks": {}, "abstaining_tasks": {}, "auc": {}, "per_task": {}}
    for name, f in SIGNALS.items():
        # Expected resolved count when ties among top-scored candidates are broken uniformly at
        # random (a fixed tie-break would reward whichever sample happens to come first).
        exp_resolved = 0.0
        covered = 0
        for t_ in tasks:
            scores = [f(c) for c in cands[t_]]
            if any(score is None for score in scores):
                continue
            covered += 1
            best = max(scores)
            top = [c for c in cands[t_] if f(c) == best]
            exp_resolved += sum(c["resolved"] for c in top) / len(top)
        report["selection"][name] = round(exp_resolved, 2)
        report["selection_covered_tasks"][name] = covered
        report["abstaining_tasks"][name] = n - covered
        allc = [c for t in tasks for c in cands[t] if f(c) is not None]
        a = auc([f(c) for c in allc if c["resolved"]], [f(c) for c in allc if not c["resolved"]])
        report["auc"][name] = round(a, 3) if a is not None else None

    # ObliGate-D is deliberately evaluated only when every cached candidate was
    # produced by the structured runner.  Older compact records lack per-node
    # execution semantics and must not be retrofitted into an abstention-aware score.
    if all("nodes" in c for v in cands.values() for c in v):
        d_expected, d_abstentions = 0.0, 0
        for task, group in cands.items():
            repro_path = exp / "runs" / task / "repro" / "repro.json"
            if not repro_path.exists():
                d_abstentions += len(group)
                continue
            for c in group:
                c["candidate_id"] = str(c["sample"])
            profiles, excluded = obligate_d.build_test_profiles(group, json.loads(repro_path.read_text()))
            portfolio = obligate_d.select_portfolio(profiles)
            ranked = obligate_d.rank_candidates(group, portfolio)
            scored = [r for r in ranked if r["status"] == "SCORED"]
            d_abstentions += len(group) - len(scored)
            if scored:
                top = max(r["score"] for r in scored)
                winners = {r["candidate_id"] for r in scored if r["score"] == top}
                d_expected += sum(c["resolved"] for c in group if str(c["sample"]) in winners) / len(winners)
        report["selection"]["ObliGate-D (discriminative portfolio)"] = round(d_expected, 2)
        report["obligate_d_abstentions"] = d_abstentions
    for t in tasks:
        report["per_task"][t] = [(c["sample"], int(c["resolved"]), f'{c["repro_pass"]}/{c["repro_total"]}',
                                  f'{c["regr_pass"]}/{c["regr_total"]}') for c in sorted(cands[t], key=lambda c: c["sample"])]
    (exp / "bestk_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k != "per_task"}, indent=2))


if __name__ == "__main__":
    main()
