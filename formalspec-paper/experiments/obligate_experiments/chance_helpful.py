"""Chance-adjusted helpful-verdict rate (obligate_experiments/PLAN_chance_helpful.md). Offline.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/chance_helpful.py
"""
from __future__ import annotations

import json
import random
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

from rq1_main import COLL
from v3_eval import X, rows_by_task, verdicts

R = X / "obligate_experiments/results"


def hx(rej, lab, cands):
    nc = sum(lab[c] for c in cands); nw = len(cands) - nc
    fw = sum(1 for c in rej if not lab[c]) / max(nw, 1); fc = sum(1 for c in rej if lab[c]) / max(nc, 1)
    return float(fw > fc), float(fc > fw)


def main():
    rep, js = [], {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    for name, role, balanced, tasks, gen, diff, judge in COLL:
        q = {"generic": rows_by_task(gen[1], False), "diff": rows_by_task(diff[1], False)}
        runs = {"generic": gen[0], "diff": diff[0]}
        per = defaultdict(lambda: np.zeros(6))  # obs h, obs x, size h, size x, part h, part x
        for t in tasks:
            for v in ("generic", "diff"):
                pd = runs[v] / "tasks" / t / "probes"
                if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
                    continue
                varying, rows, base, ver = verdicts(pd, q[v].get(t, {}), 0)
                pool = sorted(c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8) if balanced else sorted(rows)
                lab = {c: rows[c]["label"] for c in pool}
                if not lab or not (0 < sum(lab.values()) < len(lab)):
                    continue
                for p in varying:
                    if p not in ver:
                        continue
                    o = {c: rows[c]["obs"][p]["out"] for c in pool if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                    acc = {c: x in ver[p][0] for c, x in o.items()}
                    if len(set(acc.values())) < 2:
                        continue
                    cands = sorted(o); rej = [c for c in cands if not acc[c]]
                    h, x = hx(rej, lab, cands)
                    sz = [hx(list(s), lab, cands) for s in combinations(cands, len(rej))]
                    cls = defaultdict(list)
                    for c in cands:
                        cls[o[c]].append(c)
                    keys = list(cls); a = len({o[c] for c in cands if acc[c]})
                    pt = [hx([c for k in keys if k not in s for c in cls[k]], lab, cands) for s in combinations(keys, a)]
                    per[t] += np.array([h, x, np.mean([y[0] for y in sz]), np.mean([y[1] for y in sz]),
                                        np.mean([y[0] for y in pt]), np.mean([y[1] for y in pt])])
        ts = sorted(per); M = np.array([per[t] for t in ts])

        def stats(M):
            s = M.sum(0)
            share = lambda h, x: h / (h + x) if h + x else float("nan")
            return {"obs": share(s[0], s[1]), "size": share(s[2], s[3]), "part": share(s[4], s[5]), "n_verdicts_obs_hx": s[0] + s[1]}
        st0 = stats(M)
        rng = np.random.default_rng(0); B = []
        for _ in range(10000):
            B.append(stats(M[rng.integers(0, len(ts), len(ts))]))
        ex = {}
        for b in ("size", "part"):
            d = np.array([x["obs"] - x[b] for x in B]); ex[b] = [st0["obs"] - st0[b], float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))]
        js[name] = {"tasks": len(ts), **st0, "excess": ex}
        P(f"{name:15s} tasks {len(ts)}: helpful share observed {st0['obs']:.3f}; chance (same rejection size) {st0['size']:.3f}, "
          f"excess {100 * ex['size'][0]:+.1f} pp [{100 * ex['size'][1]:+.1f}, {100 * ex['size'][2]:+.1f}]; chance (same partition) {st0['part']:.3f}, "
          f"excess {100 * ex['part'][0]:+.1f} pp [{100 * ex['part'][1]:+.1f}, {100 * ex['part'][2]:+.1f}]")
    (R / "chance_helpful.txt").write_text("\n".join(rep) + "\n")
    (R / "chance_helpful.json").write_text(json.dumps(js, indent=1))


if __name__ == "__main__":
    main()
