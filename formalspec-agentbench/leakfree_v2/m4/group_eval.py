"""Evaluate group review on dev (plan: formalspec-paper/experiments/m4_groupreview/PLAN.md). No LLM calls.

Usage: python3 m4/group_eval.py <m4 dir> <arm dir>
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
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from eval import BALANCED, bootstrap, within_auc  # noqa: E402
from failure_eval import repo  # noqa: E402
from oracle import load_probes  # noqa: E402
from v2_eval import N_SUBSETS, evidence, select  # noqa: E402


def load_arm(f):
    """(task, cid) -> mean p_correct over rounds; unparsed replies are missing."""
    got, bad = defaultdict(list), 0
    for r in map(json.loads, f.open()):
        ps = r["reply"].get("patches", {})
        for c, L in r["letters"].items():
            try:
                got[r["instance_id"], c].append(float(ps[L]["p_correct"]))
            except (KeyError, TypeError, ValueError):
                bad += 1
    return {k: st.mean(v) for k, v in got.items()}, bad


def main():
    D, A = Path(sys.argv[1]), Path(sys.argv[2])
    run, tasks = D / "run", json.loads((D / "dev_tasks.json").read_text())
    orc = by_task(D / "dev_oracle.jsonl")
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, (D / "dev_judge.jsonl").open())}
    G0, bad0 = load_arm(A / "G0.jsonl"); G1, bad1 = load_arm(A / "G1.jsonl")
    per = {}
    for t in tasks:
        pd = run / "tasks" / t / "probes"
        rej, _ = evidence(pd, orc.get(t, {}))
        _, rows, _, _ = load_probes(pd)
        bal = [c for c in BALANCED if c in rows]
        lab = {c: rows[c]["label"] for c in bal}
        E = {c: rej.get(c, 0) for c in bal}
        sc = {"J": {c: judge.get((t, c), {}).get("p_correct") for c in bal},
              "G0": {c: G0.get((t, c)) for c in bal}, "G1": {c: G1.get((t, c)) for c in bal}}
        sc["F(E,J)"] = fuse(E, sc["J"]); sc["F(E,G0)"] = fuse(E, sc["G0"]); sc["F(E,G1)"] = fuse(E, sc["G1"])
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in bal if lab[c] == 1], [c for c in bal if lab[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(N_SUBSETS)]
        per[t] = {k: within_auc(v, lab, BALANCED) for k, v in sc.items()}
        per[t].update({f"sel:{k}": st.mean(select(v, lab, S) for S in subs) for k, v in sc.items()})
    print(f"tasks {len(tasks)}; candidates missing from G0 {bad0}, G1 {bad1}")
    print("arm       AUC [CI]                 selection")
    for k in ("J", "F(E,J)", "G0", "G1", "F(E,G0)", "F(E,G1)"):
        x = [per[t][k] for t in tasks]; lo, hi = bootstrap(x)
        print(f"{k:9s} {st.mean(x):.3f} [{lo:.3f}, {hi:.3f}]   {st.mean(per[t]['sel:' + k] for t in tasks):.3f}")
    print("\nDifferences:")
    res = {}
    for a, b in (("G1", "F(E,J)"), ("G1", "G0"), ("G0", "J"), ("F(E,G1)", "F(E,J)"), ("F(E,G0)", "F(E,J)")):
        x = [per[t][a] - per[t][b] for t in tasks]; lo, hi = bootstrap(x); res[a, b] = (st.mean(x), lo, hi)
        print(f"  {a} - {b}: {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    for r in ("ansible", "openlibrary"):
        ts = [t for t in tasks if repo(t) == r]
        print(f"{r} n={len(ts)}: " + ", ".join(f"{k} {st.mean(per[t][k] for t in ts):.3f}" for k in ("J", "F(E,J)", "G0", "G1")))
    m, lo, _ = res["G1", "F(E,J)"]; m2 = res["G1", "G0"][0]
    print("\nGate G:")
    print(f"  G-a G1 - F(E,J) mean {m:+.3f}, lower {lo:+.3f}: {'PASS' if m > 0 and lo > -0.02 else 'FAIL'}")
    print(f"  G-b G1 - G0 mean {m2:+.3f}: {'PASS' if m2 > 0 else 'FAIL'}")


if __name__ == "__main__":
    main()
