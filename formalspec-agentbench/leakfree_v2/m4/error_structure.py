"""Structural correlation of erroneous evidence (plan: obligate_experiments/PLAN_error_structure.md). Offline.
Usage: VERIFIED=1 python3 m4/error_structure.py
"""
from __future__ import annotations

import itertools
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from v3_eval import CONTESTED, X, rows_by_task, verdicts  # noqa: E402

V = X / "v3_dev"


def kind(o):
    m = re.match(r"EXC ([A-Za-z_][\w.]*)", o or "")
    return m.group(1).split(".")[-1] if m else "RET"


def collect(sets, tasks, pro, traces=None):
    T = {}
    for t in tasks:
        units, lab = [], None
        for si, (run, oj) in enumerate(sets):
            q = rows_by_task(oj, False)
            varying, rows, base, ver = verdicts(run / "tasks" / t / "probes", q.get(t, {}), 0)
            S = sorted(c for c in rows if rows[c]["status"] == "OK" and (not pro or (c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8)))
            lab = {**(lab or {}), **{c: rows[c]["label"] for c in S}}
            tr = {}
            if traces:
                f = traces[si] / f"{t}.jsonl"
                if f.exists():
                    tr = {r["cid"]: r for r in map(json.loads, f.open())}
            for p, (acc, _) in ver.items():
                o = {c: rows[c]["obs"][p]["out"] for c in S if p in rows[c].get("obs", {})}
                rej = frozenset(c for c, x in o.items() if x not in acc)
                if not rej or len(rej) == len(o):
                    continue
                groups = {}
                for c, x in o.items():
                    groups.setdefault(x, set()).add(c)
                part = frozenset(frozenset(g) for g in groups.values())
                reach = frozenset(l for c in tr for l in tr[c].get("obs", {}).get(p, {}).get("trace", [])) if tr else None
                sig = tuple(sorted(Counter(kind(o[c]) for c in rej).items()))
                units.append({"rej": rej, "part": part, "reach": reach, "sig": sig})
        if len(units) >= 2:
            T[t] = (units, lab)
    return T


REL = {"SameRejectedPatch": lambda a, b: bool(a["rej"] & b["rej"]),
       "SameOutputPartition": lambda a, b: a["part"] == b["part"],
       "SameChangedLines": lambda a, b: a["reach"] is not None and b["reach"] is not None and len(a["reach"]) > 0 and a["reach"] == b["reach"],
       "SameFailureSignature": lambda a, b: a["sig"] == b["sig"]}


def both_wrong(T, labels, rel, err_override=None):
    n = 0; pairs = 0
    for t, (units, lab) in T.items():
        L = labels.get(t, lab)
        errs = err_override[t] if err_override else [any(L[c] for c in u["rej"]) for u in units]
        for (i, a), (j, b) in itertools.combinations(enumerate(units), 2):
            if rel(a, b):
                pairs += 1; n += errs[i] and errs[j]
    return n, pairs


def main():
    data = {"Verified dev 92": collect([(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")], CONTESTED, False,
                                       [V / "trace_generic", V / "trace_diff"]),
            "Pro dev 80": collect([(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")],
                                  json.load(open(X / "m4_decisive/test_done.json")), True)}
    out = {}
    for name, T in data.items():
        nu = sum(len(u) for u, _ in T.values())
        ne = sum(any(l[c] for c in x["rej"]) for u, l in T.values() for x in u)
        print(f"\n== {name}: tasks with >= 2 separating verdicts {len(T)}, verdicts {nu}, erroneous {ne} ({ne / max(nu, 1):.0%})")
        out[name] = {}
        for rname, rel in REL.items():
            obs, pairs = both_wrong(T, {}, rel)
            if pairs == 0:
                print(f"  {rname:20s} no related pairs"); continue
            rng = random.Random(f"{name}-{rname}")
            n1, n2 = [], []
            for _ in range(1000):
                # N1: permute error labels within task
                ov = {}
                for t, (units, lab) in T.items():
                    e = [any(lab[c] for c in u["rej"]) for u in units]; rng.shuffle(e); ov[t] = e
                n1.append(both_wrong(T, {}, rel, ov)[0])
                # N2: permute candidate correctness within task (k fixed)
                labs = {}
                for t, (units, lab) in T.items():
                    cs = list(lab); vals = [lab[c] for c in cs]; rng.shuffle(vals); labs[t] = dict(zip(cs, vals))
                n2.append(both_wrong(T, labs, rel)[0])
            m1, m2 = sum(n1) / len(n1), sum(n2) / len(n2)
            p1 = (sum(x >= obs for x in n1) + 1) / 1001; p2 = (sum(x >= obs for x in n2) + 1) / 1001
            print(f"  {rname:20s} related pairs {pairs:5d}  both wrong {obs:5d}  | N1 mean {m1:7.1f} ratio {obs / max(m1, 1e-9):.2f} p {p1:.3f}"
                  f"  | N2 mean {m2:7.1f} ratio {obs / max(m2, 1e-9):.2f} p {p2:.3f}")
            out[name][rname] = {"pairs": pairs, "both_wrong": obs, "N1_mean": m1, "N1_p": p1, "N2_mean": m2, "N2_p": p2}
    cont = any(v.get(r, {}).get("N2_mean") and v[r]["both_wrong"] / v[r]["N2_mean"] > 1.2 and v[r]["N2_p"] < 0.05
               for v in out.values() for r in ("SameOutputPartition", "SameChangedLines"))
    print(f"\nContinue to semantic analysis: {'YES' if cont else 'NO'}")
    (X / "obligate_experiments/results/error_structure.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
