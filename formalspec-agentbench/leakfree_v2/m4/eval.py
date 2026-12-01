"""M4 evaluation (pre-registered: formalspec-paper/experiments/m4_decisive/PLAN.md).

Scoring clarifications fixed before any M4 result (smoke tests excluded) — see PLAN.md §Clarifications:
  * node outcome under a candidate: PASS -> pass; ASSERTION_FAIL / TEST_ERROR / COLLECTION_ERROR -> fail
    (every node was valid on base, so errors are patch-caused); TIMEOUT / SKIP / RUNNER_ERROR -> node abstains.
    Candidate APPLY_FAIL -> rejected (fails every test); candidate TIMEOUT -> candidate abstains (lowest score).
  * an arm with no usable signal on a task falls back to regression-only (as Agentless does); if that is also
    empty it is random (AUC 0.5, selection = random expectation).
Usage: python3 m4/eval.py <exp dir> [--out report.json]
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "analysis"))
import obligate_d  # noqa: E402

FAIL = {"ASSERTION_FAIL", "TEST_ERROR", "COLLECTION_ERROR"}
BALANCED = [f"c{i}" for i in range(8)] + [f"w{i}" for i in range(8)]
HARD = ["c0", "c1"] + [f"w{i}" for i in range(14)]


def node_val(row: dict, node: str):
    """1 pass, 0 fail, None abstain."""
    if row["status"] == "APPLY_FAIL":
        return 0
    if row["status"] != "OK":
        return None
    s = row["nodes"].get(node)
    return 1 if s == "PASS" else 0 if s in FAIL else None


def frac(row: dict, nodes: list[str]):
    vals = [v for v in (node_val(row, n) for n in nodes) if v is not None]
    return sum(vals) / len(vals) if vals else None


def script_val(row: dict, name: str):
    if row["status"] == "APPLY_FAIL":
        return 0
    if row["status"] != "OK" or name not in row.get("scripts", {}):
        return None
    return 1 if row["scripts"][name] == "RESOLVED" else 0


def arm_scores(task_dir: Path, rows: list[dict]) -> dict[str, dict[str, float | None]]:
    """Per arm: cid -> score (higher = more likely correct), or None for abstention."""
    g = {d.name: json.loads((d / "repro.json").read_text()) for d in task_dir.iterdir()
         if d.is_dir() and (d / "repro.json").exists()}
    A4 = g["A4"]
    reg, reg_unf = A4.get("regression_tests", []), A4.get("regression_tests_unfiltered", [])
    out: dict[str, dict] = {}

    def regr_fail_count(r, nodes):
        vals = [node_val(r, n) for n in nodes]
        vals = [v for v in vals if v is not None]
        return None if not vals else -sum(1 - v for v in vals)  # Agentless: fewest regression failures
    out["A1_regression"] = {r["cid"]: (regr_fail_count(r, reg) if reg else None) for r in rows}

    def obligate(kept, regnodes):
        sc = {}
        for r in rows:
            o, rr = (frac(r, kept) if kept else None), (frac(r, regnodes) if regnodes else None)
            if o is None and rr is None:
                sc[r["cid"]] = None                      # no signal: arm abstains on this candidate
            elif o is None:
                sc[r["cid"]] = 0.5 * rr                  # fallback: regression only
            else:
                sc[r["cid"]] = o + 0.5 * (rr or 0.0)
        return sc
    out["A4_obligate"] = obligate(A4.get("fail_on_base", []), reg)
    out["A4_obligation_only"] = {r["cid"]: frac(r, A4.get("fail_on_base", [])) if A4.get("fail_on_base") else None
                                 for r in rows}
    if "A6a_nogr" in g:
        out["A6a_no_grounding"] = obligate(g["A6a_nogr"].get("fail_on_base", []), reg)
    out["A6b_no_failure_filter"] = obligate(A4.get("fail_on_base", []) + A4.get("wrong_reason", []), reg)
    out["A6c_no_pinning_filter"] = obligate(A4.get("fail_on_base", []), reg_unf)
    for k in ("A4_s2", "A4_s3"):
        if k in g:
            out[f"stability_{k}"] = obligate(g[k].get("fail_on_base", []), reg)

    # Agentless rule: fewest regression failures first, then reproduction test resolved; fallback: regression.
    script_names = {n for r in rows for n in r.get("scripts", {})}
    for arm in ("A2_n40", "A3_n8"):
        for variant in ("main", "s2", "s3"):
            name = f"{arm}_{variant}"
            if variant != "main" and not any(n.startswith(f"A2_n40_{variant}") for n in script_names):
                continue
            key = arm if variant == "main" else f"stability_{arm}_{variant}"
            sc = {}
            for r in rows:
                rf = regr_fail_count(r, reg) if reg else 0
                sv = script_val(r, name) if name in script_names else None
                sc[r["cid"]] = None if rf is None and sv is None else (rf or 0) * 10 + (sv or 0)
            out[key] = sc

    # ObliGate-D (secondary): portfolio over the A4 obligation tests, statuses remapped as above.
    cands = []
    for r in rows:
        nodes = {}
        for n in A4.get("fail_on_base", []):
            v = node_val(r, n)
            nodes[n] = {"status": "PASS" if v == 1 else "ASSERTION_FAIL" if v == 0 else "TIMEOUT"}
        cands.append({"candidate_id": r["cid"], "suite_status": "OK", "nodes": nodes})
    if A4.get("fail_on_base"):
        port = obligate_d.select_portfolio(obligate_d.build_test_profiles(cands, A4)[0])
        out["A5_obligate_d"] = {x["candidate_id"]: x["score"] for x in obligate_d.rank_candidates(cands, port)}
    else:
        out["A5_obligate_d"] = {r["cid"]: None for r in rows}
    return out


def within_auc(scores: dict, labels: dict, pool: list[str]) -> float:
    p = [scores.get(c) for c in pool if labels.get(c) == 1]
    n = [scores.get(c) for c in pool if labels.get(c) == 0]
    if any(v is None for v in p + n) or not p or not n:
        if all(v is None for v in p + n):
            return 0.5  # abstained arm: no information
        lo = min(v for v in p + n if v is not None) - 1  # abstaining candidates rank last
        p = [lo if v is None else v for v in p]; n = [lo if v is None else v for v in n]
    return sum((a > b) + 0.5 * (a == b) for a in p for b in n) / (len(p) * len(n))


def best_of_k(scores: dict, labels: dict, pool: list[str], k: int = 4) -> float:
    pool = [c for c in pool if c in labels]
    vals = {c: scores.get(c) for c in pool}
    lo = min([v for v in vals.values() if v is not None] or [0]) - 1
    vals = {c: lo if v is None else v for c, v in vals.items()}
    tot = n = 0
    for sub in itertools.combinations(pool, k):
        best = max(vals[c] for c in sub)
        top = [c for c in sub if vals[c] == best]
        tot += sum(labels[c] for c in top) / len(top); n += 1
    return tot / n


def bootstrap(xs: list[float], reps: int = 10000, seed: int = 0) -> tuple[float, float]:
    rng = random.Random(seed)
    means = sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    exp = Path(a.exp)
    per_task, meta = {}, {}
    for td in sorted((exp / "tasks").iterdir()):
        if not (td / "DONE.json").exists():
            continue
        rows = [json.loads(l) for l in (td / "candidates.jsonl").open()]
        labels = {r["cid"]: r["label"] for r in rows}
        sc = arm_scores(td, rows)
        per_task[td.name] = {arm: {"auc": within_auc(s, labels, BALANCED), "best4": best_of_k(s, labels, HARD),
                                   "abstain": all(v is None for v in s.values())} for arm, s in sc.items()}
        per_task[td.name]["random"] = {"auc": 0.5, "best4": best_of_k({}, labels, HARD), "abstain": False}
        meta[td.name] = {"timeouts": sum(r["status"] == "TIMEOUT" for r in rows), "n": len(rows),
                         "apply_fail": sum(r["status"] == "APPLY_FAIL" for r in rows),
                         "seconds": sum(r.get("seconds", 0) for r in rows)}
    tasks = sorted(per_task)
    qb = [t for t in tasks if "qutebrowser" in t]
    qb_timeout = sum(meta[t]["timeouts"] for t in qb) / max(1, sum(meta[t]["n"] for t in qb))
    primary = [t for t in tasks if not (qb_timeout > 0.20 and "qutebrowser" in t)]
    arms = sorted({arm for t in tasks for arm in per_task[t]})
    summary = {}
    for arm in arms:
        ts = [t for t in primary if arm in per_task[t]]
        if not ts:
            continue
        aucs = [per_task[t][arm]["auc"] for t in ts]; b4 = [per_task[t][arm]["best4"] for t in ts]
        summary[arm] = {"n_tasks": len(ts), "auc": round(st.mean(aucs), 4), "auc_ci": [round(x, 4) for x in bootstrap(aucs)],
                        "best4": round(st.mean(b4), 4), "abstain_rate": round(sum(per_task[t][arm]["abstain"] for t in ts) / len(ts), 3)}
    paired = [per_task[t]["A4_obligate"]["auc"] - per_task[t]["A2_n40"]["auc"] for t in primary
              if "A4_obligate" in per_task[t] and "A2_n40" in per_task[t]]
    decision = None
    if paired:
        lo, hi = bootstrap(paired)
        d = st.mean(paired)
        a4, a2 = summary.get("A4_obligate", {}), summary.get("A2_n40", {})
        if a4.get("abstain_rate", 0) > 0.30 or hi < 0:
            decision = "STOP-workshop"
        elif d >= 0.05 and lo > 0 and a4["best4"] >= a2["best4"]:
            decision = "GO-method"
        else:
            decision = "PIVOT-controller" if lo <= 0 <= hi else "INCONCLUSIVE (see PLAN.md)"
        summary["paired_A4_minus_A2_auc"] = {"mean": round(d, 4), "ci": [round(lo, 4), round(hi, 4)], "n": len(paired)}
    report = {"n_tasks_done": len(tasks), "n_primary": len(primary), "qutebrowser_timeout_rate": round(qb_timeout, 3),
              "qutebrowser_excluded": qb_timeout > 0.20, "summary": summary, "decision": decision,
              "per_task": per_task, "meta": meta}
    if a.out:
        Path(a.out).write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k not in ("per_task", "meta")}, indent=2))


if __name__ == "__main__":
    main()
