"""Composition x reliability x decision-state counterfactual model (plan: PLAN_comp_reliability.md). Offline.
Usage: VERIFIED=1 python3 m4/comp_reliability.py
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from composition import load  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import X, score  # noqa: E402

V = X / "v3_dev"
QS = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]


def main():
    tasks = json.load(open(X / "m4_decisive/test_done.json"))
    D = load([(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")], X / "m4_decisive/test_judge.jsonl", tasks, True)
    items = {1: [], 2: [], 3: []}
    for t, r in D.items():
        C = [c for c in r["pool"] if r["lab"][c]]; W = [c for c in r["pool"] if not r["lab"][c]]
        if len(C) < 3 or len(W) < 3:
            continue
        rng = random.Random(f"comp-{t}"); rng.shuffle(C); rng.shuffle(W)
        for k in (1, 2, 3):
            for i in range(20):
                S = sorted({C[(i * k + j) % len(C)] for j in range(k)} | {W[(i * (4 - k) + j) % len(W)] for j in range(4 - k)})
                if len(S) != 4:
                    continue
                lab = {c: r["lab"][c] for c in S}; J = {c: r["J"][c] for c in S}
                E = {c: sum(score(S, rows, v, ver, lab)[0][c] for v, rows, b, ver in r["parts"]) for c in S}
                items[k].append((S, lab, J, E))
    out = {}
    for k in (1, 2, 3):
        base = st.mean(select(fuse(E, J), lab, S) for S, lab, J, E in items[k])
        for target in ("random", "leader"):
            rng = random.Random(f"cr-{k}-{target}"); row = []
            for q in QS:
                d = be = ha = 0.0; n = 0
                for S, lab, J, E0 in items[k]:
                    a0 = select(fuse(E0, J), lab, S)
                    Cc = [c for c in S if lab[c]]; W = [c for c in S if not lab[c]]
                    for _ in range(30):
                        E = dict(E0)
                        for _ in range(2):
                            pool = W if rng.random() < q else Cc
                            F = fuse(E, J); top = max(F, key=F.get)
                            E[top if target == "leader" and top in pool else rng.choice(pool)] -= 1
                        a = select(fuse(E, J), lab, S)
                        d += a - a0; be += max(a - a0, 0); ha += max(a0 - a, 0); n += 1
                row.append((d / n, be / n, ha / n))
            dl = [x[0] for x in row]
            bk = next((QS[i - 1] + (QS[i] - QS[i - 1]) * (-dl[i - 1]) / (dl[i] - dl[i - 1]) for i in range(1, len(QS)) if dl[i - 1] < 0 <= dl[i]), None)
            out[(k, target)] = {"base_acc": base, "rows": row, "break_even": bk}
            print(f"k={k} ({k}c+{4 - k}w, base acc {base:.3f}, incorrect share {(4 - k) / 4:.2f}) {target:6s}: " +
                  " ".join(f"q{q:.1f} {x[0]:+.3f}(b{x[1]:.3f}/h{x[2]:.3f})" for q, x in zip(QS, row)) +
                  f"  break-even q {bk:.2f}" if bk is not None else "  break-even q n/a")
    pred = all(out[(1, t)]["break_even"] and out[(3, t)]["break_even"] and out[(1, t)]["break_even"] > out[(3, t)]["break_even"] for t in ("random", "leader"))
    print(f"\nPrediction (break-even decreases with k): {'HOLDS' if pred else 'DOES NOT HOLD'}")
    json.dump({f"{k}|{t}": v for (k, t), v in out.items()}, open(X / "obligate_experiments/results/comp_reliability.json", "w"), indent=1)


if __name__ == "__main__":
    main()
