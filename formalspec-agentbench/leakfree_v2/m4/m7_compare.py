"""M7 decision rules: generated requirements vs none on the 92 contested Verified tasks (plan: m7_genreq_verified/PLAN.md).

Usage: python3 m4/m7_compare.py <data dir> <run dir> <m5 oracle> <m5 judge> <m7 oracle> <m7 judge>
No LLM calls. Same per-task selection as m4/verified_eval.py; paired task bootstrap (10,000, seed 0).
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from oracle import load_probes  # noqa: E402
from v2_eval import evidence, select  # noqa: E402


def arms(run, t, orc, judge):
    pd = run / "tasks" / t / "probes"
    rej, _ = evidence(pd, orc.get(t, {}))
    _, rows, _, _ = load_probes(pd)
    S = sorted(rows)
    lab = {c: rows[c]["label"] for c in S}
    J = {c: judge.get((t, c), {}).get("p_correct") for c in S}
    E = {c: rej.get(c, 0) for c in S}
    return {"Random": st.mean(lab.values()), "J": select(J, lab, S), "E": select(E, lab, S),
            "F": select(fuse(E, J), lab, S), "k": sum(lab.values())}, J, lab


def ci(d):
    rng = random.Random(0)
    bs = sorted(st.mean(rng.choice(d) for _ in d) for _ in range(10000))
    return f"{st.mean(d):+.3f} [{bs[250]:+.3f}, {bs[9750]:+.3f}]", bs[250], bs[9750]


def main():
    data, run = Path(sys.argv[1]), Path(sys.argv[2])
    o5, o7 = by_task(sys.argv[3]), by_task(sys.argv[5])
    j5, j7 = ({(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(p).open())} for p in (sys.argv[4], sys.argv[6]))
    ts = json.loads((data / "contested.json").read_text())
    a5, a7, sep = {}, {}, {"M5": [], "M7": []}
    for t in ts:
        a5[t], J5, lab = arms(run, t, o5, j5)
        a7[t], J7, _ = arms(run, t, o7, j7)
        for name, J in (("M5", J5), ("M7", J7)):
            c = [J[x] for x in lab if lab[x] and J[x] is not None]; w = [J[x] for x in lab if not lab[x] and J[x] is not None]
            if c and w:
                sep[name].append(st.mean(c) - st.mean(w))
    print(f"tasks {len(ts)}")
    print("arm      M5 (no requirements)   M7 (generated)   Pass@1 M5 / M7")
    for k in ("Random", "J", "E", "F"):
        m5, m7 = st.mean(a5[t][k] for t in ts), st.mean(a7[t][k] for t in ts)
        print(f"{k:7s}  {m5:.3f}                  {m7:.3f}            {(343 + 92 * m5) / 500:.3f} / {(343 + 92 * m7) / 500:.3f}")
    s, lo, hi = ci([a7[t]["F"] - a7[t]["Random"] for t in ts])
    verdict = "generated requirements rescue ObliGate on Verified" if lo > 0 else "still harmful" if hi < 0 else "inconclusive"
    print(f"\nRule 1  F(E',J') - Random: {s} -> {verdict}")
    s, lo, hi = ci([a7[t]["J"] - a5[t]["J"] for t in ts])
    print(f"Rule 2  J' - J: {s} -> {'the ledger helps the review' if lo > 0 else 'not shown'}")
    print(f"Also    E' - E: {ci([a7[t]['E'] - a5[t]['E'] for t in ts])[0]};  F' - F: {ci([a7[t]['F'] - a5[t]['F'] for t in ts])[0]};"
          f"  J' - Random: {ci([a7[t]['J'] - a7[t]['Random'] for t in ts])[0]}")
    print(f"mean p_correct(correct) - p_correct(incorrect): M5 {st.mean(sep['M5']):+.2f}, M7 {st.mean(sep['M7']):+.2f}")
    for kk in (1, 2, 3):
        x = [t for t in ts if a5[t]["k"] == kk]
        print(f"  {kk} of 4 correct (n={len(x)}): Random {st.mean(a5[t]['Random'] for t in x):.3f}  "
              + "  ".join(f"{k} {st.mean(a5[t][k] for t in x):.3f}->{st.mean(a7[t][k] for t in x):.3f}" for k in ("J", "E", "F")))


if __name__ == "__main__":
    main()
