"""M4 v2 evaluation (formalspec-paper/experiments/m4_decisive/M4V2_PLAN.md).

Arms on the balanced pool: A2 (Agentless n40), A3 (n8), A4, J, E (probes: -rejections by checker and preservation evidence),
F(A4,J), F(E,J). F is parameter-free within-task rank fusion. Metrics: within-task AUC and selection accuracy on 120 seeded
1-correct + 3-incorrect subsets, with task-level bootstrap.

Usage: python3 m4/v2_eval.py <run dir> <task list json> <oracle jsonl> <judge jsonl>
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from eval import BALANCED, arm_scores, within_auc, bootstrap  # noqa: E402
from oracle import load_probes  # noqa: E402
from oracle_eval import informative  # noqa: E402
from dev_adjudication_eval import fuse, ranks  # noqa: E402

N_SUBSETS = 120
ARMS = ("A2_n40", "A3_n8", "A4", "J", "E", "F(A4,J)", "F(E,J)")


def evidence(pd: Path, q: dict) -> tuple[dict, dict]:
    """Candidate -> -(rejections); plus per-task coverage facts."""
    varying, rows, base, _ = load_probes(pd)
    rej = {c: 0 for c in rows}
    n_inf = 0
    for p in varying:
        out = {c: r["obs"][p]["out"] for c, r in rows.items() if r["status"] == "OK" and p in r.get("obs", {})}
        b = base[p]["out"]
        if base[p]["tag"] == "PRESERVE" and b.startswith("RET "):
            v = {c: o == b for c, o in out.items()}
        elif p in q:
            ok = set(q[p]["checker_ok"])
            v = {c: o in ok for c, o in out.items()}
        else:
            continue
        if informative(v):
            n_inf += 1
            for c, good in v.items():
                rej[c] -= not good
    return rej, {"varying": len(varying), "informative": n_inf}


def select(scores: dict, labels: dict, S: list[str]) -> float:
    r = ranks({c: scores.get(c) for c in S})
    m = max(r.values())
    top = [c for c in S if r[c] == m]
    return sum(labels[c] for c in top) / len(top)


def fused_select(a: dict, b: dict, labels: dict, S: list[str]) -> float:
    return select(fuse({c: a.get(c) for c in S}, {c: b.get(c) for c in S}), labels, S)


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    q: dict = {}
    for r in map(json.loads, Path(sys.argv[3]).open()):
        q.setdefault(r["instance_id"], {})[r["probe"]] = r
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    per, meta, skipped = {}, {}, []
    for t in tasks:
        td = run / "tasks" / t
        if not (td / "candidates.jsonl").exists() or not (td / "probes" / "cands.jsonl").exists():
            skipped.append(t); continue
        rows = [r for r in map(json.loads, (td / "candidates.jsonl").open()) if r["cid"] in BALANCED]
        labels = {r["cid"]: r["label"] for r in rows}
        sc = arm_scores(td, rows)
        J = {c: judge.get((t, c), {}).get("p_correct") for c in labels}
        E, cov = evidence(td / "probes", q.get(t, {}))
        arms = {"A2_n40": sc["A2_n40"], "A3_n8": sc["A3_n8"], "A4": sc["A4_obligate"], "J": J,
                "E": {c: E.get(c) for c in labels}}
        pool = {"F(A4,J)": fuse(arms["A4"], J), "F(E,J)": fuse(arms["E"], J)}
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in labels if labels[c] == 1], [c for c in labels if labels[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(N_SUBSETS)]
        res = {k: within_auc(s, labels, BALANCED) for k, s in {**arms, **pool}.items()}
        for k, s in arms.items():
            res[f"sel:{k}"] = st.mean(select(s, labels, S) for S in subs)
        res["sel:F(A4,J)"] = st.mean(fused_select(arms["A4"], J, labels, S) for S in subs)
        res["sel:F(E,J)"] = st.mean(fused_select(arms["E"], J, labels, S) for S in subs)
        res["sel:base"] = st.mean(sum(labels[c] for c in S) / len(S) for S in subs)
        per[t] = res
        meta[t] = {**cov, "n": len(rows), "timeouts": sum(r["status"] == "TIMEOUT" for r in rows)}
    repo = lambda t: t.split("__")[1].split("-")[0]
    qb = [t for t in per if repo(t) == "qutebrowser"]
    qb_rate = sum(meta[t]["timeouts"] for t in qb) / max(1, sum(meta[t]["n"] for t in qb))
    primary = [t for t in per if not (qb_rate > 0.20 and repo(t) == "qutebrowser")]
    print(f"tasks {len(per)} / {len(tasks)} (missing {len(skipped)}); primary {len(primary)}; "
          f"qutebrowser timeout rate {qb_rate:.2f}")
    print(f"tasks with informative probe evidence: {sum(meta[t]['informative'] > 0 for t in primary)}/{len(primary)}")

    def row(k, ts):
        xs = [per[t][k] for t in ts]
        lo, hi = bootstrap(xs)
        return f"{st.mean(xs):.3f} [{lo:.3f}, {hi:.3f}]"
    print(f"\n{'arm':10s} {'AUC':22s} selection")
    for k in ARMS:
        print(f"{k:10s} {row(k, primary):22s} {row('sel:' + k, primary)}")
    print(f"base rate  {'':22s} {row('sel:base', primary)}")

    def diff(a, b, ts):
        d = [per[t][a] - per[t][b] for t in ts]
        lo, hi = bootstrap(d)
        return st.mean(d), lo, hi
    print("\npaired differences (mean, 95% CI):")
    for a, b in [("F(E,J)", "F(A4,J)"), ("sel:F(E,J)", "sel:F(A4,J)"), ("F(E,J)", "J"), ("F(E,J)", "A2_n40"),
                 ("A4", "A2_n40"), ("F(A4,J)", "A4"), ("sel:F(E,J)", "sel:A2_n40")]:
        m, lo, hi = diff(a, b, primary)
        print(f"  {a:12s} - {b:12s} {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    m, lo, hi = diff("F(E,J)", "F(A4,J)", primary)
    verdict = "CONFIRMED" if lo > 0 else "NOT CONFIRMED (worse)" if hi < 0 else "INCONCLUSIVE"
    print(f"\nPRIMARY: F(E,J) - F(A4,J) AUC {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {verdict}")
    print("\nper repository:")
    for r_ in sorted({repo(t) for t in per}):
        ts = [t for t in per if repo(t) == r_]
        print(f"  {r_:14s} n={len(ts):2d}", end="")
        for k in ("A2_n40", "A4", "J", "F(A4,J)", "F(E,J)"):
            print(f"  {k} {st.mean(per[t][k] for t in ts):.3f}", end="")
        if len(ts) >= 5:
            m, lo, hi = diff("F(E,J)", "F(A4,J)", ts)
            print(f"  gain {m:+.3f} [{lo:+.3f}, {hi:+.3f}]", end="")
        print(f"  evidence {sum(meta[t]['informative'] > 0 for t in ts)}/{len(ts)}")


if __name__ == "__main__":
    main()
