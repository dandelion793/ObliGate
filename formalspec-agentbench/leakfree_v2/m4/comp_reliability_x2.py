"""v2: leader-targeted placement now breaks ties among top-fused candidates uniformly at random. v1 used max(F),
which returns the first key; candidate ids sort correct-first (c*, w*), so tied leaders were always correct. Random placement
is unchanged (identical rng stream). Cross-data replication of the composition x reliability x decision-state model (PLAN_comp_reliability.md). Offline.
Usage: VERIFIED=1 python3 m4/comp_reliability_x.py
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
from v3_eval import CONTESTED, X, score  # noqa: E402

V = X / "v3_dev"; F3 = X / "v3_frozen"
QS = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]


def curve(items, target, nsim, seed):
    """items: list of (S, lab, J, E) for ONE task -> mean Delta acc per q."""
    rng = random.Random(seed); out = []
    for q in QS:
        tot = 0.0; n = 0
        for S, lab, J, E0 in items:
            a0 = select(fuse(E0, J), lab, S); C = [c for c in S if lab[c]]; W = [c for c in S if not lab[c]]
            for _ in range(nsim):
                E = dict(E0)
                for _ in range(2):
                    pool = W if rng.random() < q else C
                    if target == "leader":
                        F = fuse(E, J); mx = max(F.values())
                        top = rng.choice(sorted(c for c in F if F[c] == mx))  # uniform among tied leaders (v2 fix)
                        E[top if top in pool else rng.choice(pool)] -= 1
                    else:
                        E[rng.choice(pool)] -= 1
                tot += select(fuse(E, J), lab, S) - a0; n += 1
        out.append(tot / n)
    return out


def breakeven(c):
    if c[0] >= 0:
        return "<0.3"
    for i in range(1, len(QS)):
        if c[i - 1] < 0 <= c[i]:
            return QS[i - 1] + (QS[i] - QS[i - 1]) * (-c[i - 1]) / (c[i] - c[i - 1])
    return ">0.9"


def fmt(b):
    return b if isinstance(b, str) else f"{b:.2f}"


def summarize(name, per_task):
    for k in (1, 2, 3):
        for target in ("random", "leader"):
            curves = [v[(k, target)] for v in per_task.values() if (k, target) in v]
            if not curves:
                continue
            mean = [st.mean(c[i] for c in curves) for i in range(len(QS))]
            rng = random.Random(f"{name}-{k}-{target}"); bs = []
            for _ in range(2000):
                smp = [rng.choice(curves) for _ in curves]
                bs.append(breakeven([st.mean(c[i] for c in smp) for i in range(len(QS))]))
            num = sorted(b if not isinstance(b, str) else (0.0 if b == "<0.3" else 1.0) for b in bs)
            lo, hi = num[len(num) // 40], num[-len(num) // 40 - 1]
            show = lambda x: "<0.3" if x == 0.0 else (">0.9" if x == 1.0 else f"{x:.2f}")
            print(f"  {name:18s} k={k} n={len(curves):3d} {target:6s} break-even {fmt(breakeven(mean)):>5s} [{show(lo)}, {show(hi)}]  "
                  f"dAcc@q0.5 {mean[2]:+.3f}  @q0.7 {mean[4]:+.3f}")


def main():
    res = {}
    for name, sets, judge, tl in (("Verified dev", [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")], X / "m7_genreq_verified/judge.jsonl", CONTESTED),
                                  ("Verified fresh", [(F3 / "run_generic", F3 / "pooled68/oracle_generic.jsonl"), (F3 / "run_diff", F3 / "pooled68/oracle_diff.jsonl")], F3 / "pooled68/judge.jsonl", json.load(open(F3 / "fresh_tasks.json")))):
        D = load(sets, judge, tl, False); per = {}
        for t, r in D.items():
            S = r["pool"]; k = sum(r["lab"].values())
            if len(S) != 4 or k not in (1, 2, 3):
                continue
            lab = r["lab"]; J = r["J"]
            E = {c: sum(score(S, rows, v, ver, lab)[0][c] for v, rows, b, ver in r["parts"]) for c in S}
            per[t] = {(k, tg): curve([(S, lab, J, E)], tg, 200, f"{t}-{tg}") for tg in ("random", "leader")}
        summarize(name, per); res[name] = {t: {f"{k}|{g}": c for (k, g), c in v.items()} for t, v in per.items()}
    tasks = json.load(open(X / "m4_decisive/test_done.json"))
    D = load([(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")], X / "m4_decisive/test_judge.jsonl", tasks, True)
    per = {}
    for t, r in D.items():
        C = [c for c in r["pool"] if r["lab"][c]]; W = [c for c in r["pool"] if not r["lab"][c]]
        if len(C) < 3 or len(W) < 3:
            continue
        rng = random.Random(f"comp-{t}"); rng.shuffle(C); rng.shuffle(W); per[t] = {}
        for k in (1, 2, 3):
            its = []
            for i in range(20):
                S = sorted({C[(i * k + j) % len(C)] for j in range(k)} | {W[(i * (4 - k) + j) % len(W)] for j in range(4 - k)})
                if len(S) == 4:
                    lab = {c: r["lab"][c] for c in S}; J = {c: r["J"][c] for c in S}
                    its.append((S, lab, J, {c: sum(score(S, rows, v, ver, lab)[0][c] for v, rows, b, ver in r["parts"]) for c in S}))
            for tg in ("random", "leader"):
                per[t][(k, tg)] = curve(its, tg, 30, f"{t}-{k}-{tg}")
    summarize("Pro recomposition", per)
    res["Pro"] = {t: {f"{k}|{g}": c for (k, g), c in v.items()} for t, v in per.items()}
    json.dump(res, open(X / "obligate_experiments/results/comp_reliability_x2.json", "w"))


if __name__ == "__main__":
    main()
