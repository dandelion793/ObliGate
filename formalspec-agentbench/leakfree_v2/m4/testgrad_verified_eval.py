"""Pass@1 of the TestGRAD reimplementation in TestGRAD's own N=4 Verified setting (plan: m6_testgrad_pro/PLAN.md addendum).

Usage: python3 m4/testgrad_verified_eval.py <data dir> <testgrad out dir>
Labels come from the candidate ids (c* resolved, w* not), as written by m4/verified_setup.py. No LLM calls.
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from v2_eval import select  # noqa: E402

ALL_OK, N = 343, 500  # from experiments/m5_verified/result.txt
PAPER, RANDOM_P1, OBLIGATE_P1 = 0.842, 0.787, 0.778


def main():
    data, out = Path(sys.argv[1]), Path(sys.argv[2])
    contested = json.loads((data / "contested.json").read_text())
    per, meta, missing = {}, {}, []
    for t in contested:
        f = out / t / "result.json"
        if not f.exists():
            missing.append(t); continue
        r = json.loads(f.read_text())
        S = sorted(r["scores"])
        lab = {c: int(c.startswith("c")) for c in S}
        per[t] = {"T": select(r["scores"], lab, S), "Random": st.mean(lab.values()), "k": sum(lab.values())}
        meta[t] = r
    ts = list(per)
    print(f"contested {len(contested)}, evaluated {len(ts)}, missing {len(missing)}")
    print(f"loss reached 0: {sum(meta[t]['loss'] == 0 for t in ts)}/{len(ts)}")
    for k in ("Random", "T"):
        acc = st.mean(per[t][k] for t in ts)
        # missing contested tasks are counted at their random expectation (none expected)
        p1 = (ALL_OK + sum(per[t][k] for t in ts) + 0.5 * len(missing)) / N
        print(f"{k:7s} contested acc {acc:.3f}  Pass@1 {p1:.3f}")
    rng = random.Random(0)
    d = [per[t]["T"] - per[t]["Random"] for t in ts]
    bs = sorted(st.mean(rng.choice(d) for _ in d) for _ in range(10000))
    print(f"T - Random (contested acc) {st.mean(d):+.3f} [{bs[250]:+.3f}, {bs[9750]:+.3f}]")
    for k in (1, 2, 3):
        xs = [t for t in ts if per[t]["k"] == k]
        if xs:
            print(f"  {k} of 4 correct (n={len(xs)}): Random {st.mean(per[t]['Random'] for t in xs):.3f}, "
                  f"T {st.mean(per[t]['T'] for t in xs):.3f}, loss0 {sum(meta[t]['loss'] == 0 for t in xs)}")
    p1 = (ALL_OK + sum(per[t]["T"] for t in ts) + 0.5 * len(missing)) / N
    reading = "close to the paper" if p1 >= 0.820 else "not faithful enough" if p1 <= 0.800 else "partial"
    print(f"\nPaper 0.842; ObliGate {OBLIGATE_P1}; random {RANDOM_P1}. Reading (pre-registered): {reading}")


if __name__ == "__main__":
    main()
