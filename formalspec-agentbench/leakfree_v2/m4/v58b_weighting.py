import sys; sys.path.insert(0, "m4")  # v5.8b post-hoc weighting check (PLAN_v58b_offline.md, addendum W)
import numpy as np
from collections import defaultdict
from rq1_main import COLL
from v3_eval import rows_by_task, verdicts
from v58_offline import hx, part_expect
for name, role, balanced, tasks, gen, diff, judge in COLL:
    q = {"generic": rows_by_task(gen[1], False), "diff": rows_by_task(diff[1], False)}; runs = {"generic": gen[0], "diff": diff[0]}
    per = {}
    for t in tasks:
        s = np.zeros(4)
        for v in ("generic", "diff"):
            pd = runs[v] / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists(): continue
            varying, rows, base, ver = verdicts(pd, q[v].get(t, {}), 0)
            pool = sorted(c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8) if balanced else sorted(rows)
            lab = {c: rows[c]["label"] for c in pool}
            if not lab or not (0 < sum(lab.values()) < len(lab)): continue
            for p in varying:
                if p not in ver: continue
                o = {c: rows[c]["obs"][p]["out"] for c in pool if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                a = {c: x in ver[p][0] for c, x in o.items()}
                if len(set(a.values())) < 2: continue
                h, x = hx([c for c in o if not a[c]], lab, sorted(o)); eh, ex = part_expect(o, a, lab)
                s += np.array([h, x, eh, ex])
        if s[0] + s[1] > 0 and s[2] + s[3] > 0: per[t] = s
    M = np.array(list(per.values())); S = M.sum(0)
    pooled = S[0] / (S[0] + S[1]) - S[2] / (S[2] + S[3])
    tw = np.mean([m[0] / (m[0] + m[1]) - m[2] / (m[2] + m[3]) for m in M])
    n = M[:, 0] + M[:, 1]; ex = np.array([m[0] / (m[0] + m[1]) - m[2] / (m[2] + m[3]) for m in M])
    top = np.argsort(-n)[:5]
    print(f"{name:15s} tasks {len(M)} verdicts {int(n.sum())}: pooled {100*pooled:+.1f}  task-mean {100*tw:+.1f}; top-5 tasks hold {int(n[top].sum())} verdicts, their excess {[round(100*e) for e in ex[top]]}")
