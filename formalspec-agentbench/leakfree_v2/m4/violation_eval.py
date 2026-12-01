"""Evaluate per-requirement violation review (plan: formalspec-paper/experiments/m4_violation/PLAN.md). No LLM calls.

Usage: python3 m4/violation_eval.py <m4 dir> <out dir>
Only tasks whose every (candidate, requirement) call exists are evaluated.
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import gen_repro  # noqa: E402
import v1_task  # noqa: E402
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from eval import BALANCED, arm_scores, bootstrap, within_auc  # noqa: E402
from failure_eval import repo  # noqa: E402
from oracle import load_probes  # noqa: E402
from v2_eval import N_SUBSETS, evidence, select  # noqa: E402


def main():
    D, O = Path(sys.argv[1]), Path(sys.argv[2])
    run = D / "run"
    orc = by_task(D / "test_oracle.jsonl")
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, (D / "test_judge.jsonl").open())}
    calls = defaultdict(list)
    for r in map(json.loads, (O / "calls.jsonl").open()):
        calls[r["instance_id"], r["cid"]].append(r)
    tasks = sorted({t for t, _ in calls})
    per, rate, ver = {}, {0: [], 1: []}, defaultdict(int)
    for t in tasks:
        pd = run / "tasks" / t / "probes"
        _, rows, _, _ = load_probes(pd)
        bal = [c for c in BALANCED if c in rows and (t, c) in calls]
        n = calls[t, bal[0]][0]["n_reqs"] if bal else 0
        if not bal or any(len({r["req_index"] for r in calls[t, c]}) < n for c in bal):
            continue
        lab = {c: rows[c]["label"] for c in bal}
        rej, _ = evidence(pd, orc.get(t, {}))
        crows = [r for r in map(json.loads, (run / "tasks" / t / "candidates.jsonl").open()) if r["cid"] in BALANCED]
        A4 = arm_scores(run / "tasks" / t, crows)["A4_obligate"]
        J = {c: judge.get((t, c), {}).get("p_correct") for c in bal}
        E = {c: rej.get(c, 0) for c in bal}
        V = {c: -sum(r["verified"] for r in calls[t, c]) for c in bal}
        Vraw = {c: -sum(r.get("verdict") in ("CONTRADICTION", "OMISSION") for r in calls[t, c]) for c in bal}
        for c in bal:
            rate[lab[c]].append(V[c] < 0)
            for r in calls[t, c]:
                ver[r.get("verdict"), r["verified"]] += 1
        base = {"J": J, "E": E, "A4": {c: A4.get(c) for c in bal}, "V": V, "Vraw": Vraw}
        arms = {"F(E,J)": ("E", "J"), "F(A4,J)": ("A4", "J"), "F(V,J)": ("V", "J"), "F(Vraw,J)": ("Vraw", "J"), "F(V,F(E,J))": ("V", "E", "J")}

        def score(k, S):
            if k in base:
                return {c: base[k][c] for c in S}
            p = arms[k]
            f = fuse({c: base[p[-2]][c] for c in S}, {c: base[p[-1]][c] for c in S})
            return fuse({c: base[p[0]][c] for c in S}, f) if len(p) == 3 else f
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in bal if lab[c] == 1], [c for c in bal if lab[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(N_SUBSETS)]
        keys = (*base, *arms)
        per[t] = {k: within_auc(score(k, bal), lab, BALANCED) for k in keys}
        per[t].update({f"sel:{k}": st.mean(select(score(k, S), lab, S) for S in subs) for k in keys})
        raw = v1_task.load_task(t)["requirements"]
        per[t]["split_ok"] = len(gen_repro._obligations(raw)) == n
    ts = list(per)
    print(f"complete tasks {len(ts)} of {len(tasks)} started")
    print("verdicts (verdict, verified):", dict(ver))
    print(f"candidates with >=1 verified violation: incorrect {st.mean(rate[0]):.2f} (n={len(rate[0])}), correct {st.mean(rate[1]):.2f} (n={len(rate[1])})")
    print("arm           AUC [CI]                 selection")
    for k in ("J", "V", "Vraw", "E", "A4", "F(A4,J)", "F(E,J)", "F(V,J)", "F(Vraw,J)", "F(V,F(E,J))"):
        x = [per[t][k] for t in ts]; lo, hi = bootstrap(x)
        print(f"{k:13s} {st.mean(x):.3f} [{lo:.3f}, {hi:.3f}]   {st.mean(per[t]['sel:' + k] for t in ts):.3f}")
    print("\nDifferences:")
    for a, b in (("F(V,J)", "J"), ("F(Vraw,J)", "J"), ("F(V,J)", "F(A4,J)"), ("F(V,J)", "F(E,J)"), ("F(V,F(E,J))", "F(E,J)")):
        x = [per[t][a] - per[t][b] for t in ts]; lo, hi = bootstrap(x)
        print(f"  {a} - {b}: {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    ok = [t for t in ts if per[t]["split_ok"]]
    if ok:
        x = [per[t]["F(V,J)"] - per[t]["J"] for t in ok]; lo, hi = bootstrap(x)
        print(f"  F(V,J) - J on {len(ok)} tasks the frozen splitter handled: {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    print("\nPer repository (F(V,J) - J):")
    pos = 0
    for r in ("openlibrary", "qutebrowser"):
        rt = [t for t in ts if repo(t) == r]
        if rt:
            x = [per[t]["F(V,J)"] - per[t]["J"] for t in rt]; lo, hi = bootstrap(x); pos += st.mean(x) > 0
            print(f"  {r} n={len(rt)}: V {st.mean(per[t]['V'] for t in rt):.3f}, J {st.mean(per[t]['J'] for t in rt):.3f}, gain {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    g = st.mean(per[t]["F(V,J)"] - per[t]["J"] for t in ts)
    sep = st.mean(rate[0]) - st.mean(rate[1])
    print(f"\nGate V: gain {g:+.3f}, positive repositories {pos}/2, violation-rate gap {sep:+.2f}: "
          f"{'PASS' if g >= 0.02 and pos == 2 and sep >= 0.10 else 'FAIL'}")


if __name__ == "__main__":
    main()
