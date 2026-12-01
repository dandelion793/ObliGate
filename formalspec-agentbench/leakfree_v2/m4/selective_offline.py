"""Step 1 (plan: obligate_experiments/PLAN_selective.md): selective selection + objective-violation evidence. Offline.
Usage: VERIFIED=1 python3 m4/selective_offline.py
"""
from __future__ import annotations

import json
import random
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
import v1_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from oracle import load_probes  # noqa: E402
from redesign_offline import lex  # noqa: E402
from v2_eval import N_SUBSETS, select  # noqa: E402
from v3_eval import CONTESTED, X, rows_by_task, score, verdicts  # noqa: E402

V = X / "v3_dev"
CRASH = {"TypeError", "AttributeError", "NameError", "UnboundLocalError", "RecursionError", "ImportError",
         "ModuleNotFoundError", "KeyError", "IndexError", "ZeroDivisionError", "AssertionError", "TimeoutError"}


def exc_name(out):
    m = re.match(r"EXC ([A-Za-z_][\w.]*)", out)
    return m.group(1).split(".")[-1] if m else None


def load(key):
    if key == "DV":
        sets = [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")]
        tasks, judge, pro = CONTESTED, X / "m7_genreq_verified/judge.jsonl", False
        text = lambda t: verified_task._rows()[t]["problem_statement"]
    else:
        sets = [(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")]
        tasks, judge, pro = json.load(open(X / "m4_decisive/test_done.json")), X / "m4_decisive/test_judge.jsonl", True
        import importlib
        orig = importlib.import_module("v1_task")
        text = None
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    qs = [(r, rows_by_task(o, False)) for r, o in sets]
    out = {}
    for t in tasks:
        issue = text(t) if text else ""
        E = Eo = None; n_inf = 0; rows0 = None; orej = []
        for run, q in qs:
            pd = run / "tasks" / t / "probes"
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
            S = sorted(c for c in rows if not pro or (c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8))
            rows0 = rows0 or rows
            lab = {c: rows[c]["label"] for c in S}
            e, _, ni, _, _ = score(S, rows, varying, ver, lab)
            eo = {c: 0 for c in S}
            for p in varying:
                if not base[p]["out"].startswith("RET"):
                    continue
                o = {c: rows[c]["obs"][p]["out"] for c in S if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                if not any(x.startswith("RET") for x in o.values()):
                    continue
                for c, x in o.items():
                    n = exc_name(x)
                    if n in CRASH and not re.search(r"\b" + re.escape(n) + r"\b", issue):
                        eo[c] -= 1; orej.append((c, lab[c]))
            E = e if E is None else {c: E[c] + e[c] for c in E}
            Eo = eo if Eo is None else {c: Eo[c] + eo[c] for c in Eo}
            n_inf += ni
        S = sorted(E); lab = {c: rows0[c]["label"] for c in S}
        J = {c: (jd.get((t, c)) if jd.get((t, c)) is not None else 0.5) for c in S}
        out[t] = {"S": S, "lab": lab, "E": E, "Eo": Eo, "J": J, "n_inf": n_inf, "orej": orej, "pro": pro}
    return out


def margin(sc):
    v = sorted(sc.values(), reverse=True)
    return v[0] - v[1] if len(v) > 1 else 0.0


def item(r, S):
    lab = {c: r["lab"][c] for c in S}
    E = {c: r["E"][c] for c in S}; J = {c: r["J"][c] for c in S}; Eo = {c: r["Eo"][c] for c in S}
    F = fuse(E, J)
    bestE = {c for c in S if E[c] == max(E.values())}; bestJ = max(S, key=lambda c: J[c])
    return {"F": select(F, lab, S), "J": select(J, lab, S), "Eo": select(Eo, lab, S), "LexEoF": select(lex(Eo, F), lab, S),
            "C1": margin(F), "C2": r["n_inf"], "C3": (1 if bestJ in bestE else 0) + 1e-3 * margin(F), "CJ": margin(J),
            "obj_cov": any(v < 0 for v in Eo.values())}


def items(D):
    out = {}
    for t, r in D.items():
        if r["pro"]:
            C = sorted(c for c in r["S"] if r["lab"][c]); W = sorted(c for c in r["S"] if not r["lab"][c])
            if not C or not W:
                continue
            rng = random.Random(f"{t}-v2")
            out[t] = [item(r, sorted([rng.choice(C)] + rng.sample(W, min(3, len(W))))) for _ in range(N_SUBSETS)]
        else:
            out[t] = [item(r, r["S"])]
    return out


def curve(its, acc_key, conf_key):
    """Expected selective accuracy at each coverage with ties in confidence broken at random."""
    xs = sorted(((i[conf_key], i[acc_key]) for i in its), key=lambda z: -z[0])
    groups = []
    for c, a in xs:
        if groups and groups[-1][0] == c:
            groups[-1][1].append(a)
        else:
            groups.append([c, [a]])
    N = len(xs); cum, taken, res = 0.0, 0, []
    for _, accs in groups:
        m = st.mean(accs)
        for _ in accs:
            cum += m; taken += 1; res.append(cum / taken)
    return res  # res[k-1] = accuracy at coverage k/N


def at(res, cov):
    k = max(1, round(cov * len(res)))
    return res[k - 1]


def report(name, D):
    I = items(D); ts = list(I); flat = [x for t in ts for x in I[t]]
    print(f"\n== {name} (tasks {len(ts)}, items {len(flat)})")
    print(f"   overall: F {st.mean(x['F'] for x in flat):.3f}  J {st.mean(x['J'] for x in flat):.3f}")
    rows = [("F conf C1 margin", "F", "C1"), ("F conf C2 evidence", "F", "C2"), ("F conf C3 E-J agree", "F", "C3"),
            ("J conf J-margin", "J", "CJ")]
    for lbl, a, c in rows:
        res = curve(flat, a, c)
        aurc = st.mean(1 - x for x in res)
        rng = random.Random(0); diffs = []
        for _ in range(1000):
            bt = [rng.choice(ts) for _ in ts]; bf = [x for t in bt for x in I[t]]
            rr = curve(bf, a, c); diffs.append(at(rr, 0.5) - rr[-1])
        diffs.sort()
        print(f"   {lbl:22s} acc@100 {res[-1]:.3f} @75 {at(res, .75):.3f} @50 {at(res, .5):.3f} @25 {at(res, .25):.3f}  "
              f"AURC {aurc:.3f}  @50-@100 {at(res, .5) - res[-1]:+.3f} [{diffs[25]:+.3f}, {diffs[975]:+.3f}]")
    # 1b objective violations
    rej = [(c, l) for r in D.values() for c, l in r["orej"]]
    inc_share = st.mean(1 - l for r in D.values() for c, l in r["lab"].items())
    prec = st.mean(1 - l for _, l in rej) if rej else float("nan")
    cov = sum(any(v < 0 for v in r["Eo"].values()) for r in D.values())
    print(f"   objective rejections {len(rej)}: precision (incorrect share among rejected) {prec:.3f} vs pool incorrect "
          f"share {inc_share:.3f}; tasks covered {cov}/{len(D)}")
    print(f"   selection: E_obj alone {st.mean(x['Eo'] for x in flat):.3f}  Lex(E_obj,F) {st.mean(x['LexEoF'] for x in flat):.3f}"
          f"  vs F {st.mean(x['F'] for x in flat):.3f}")
    rng = random.Random(1); dd = []
    per = {t: st.mean(x["LexEoF"] - x["F"] for x in I[t]) for t in ts}
    for _ in range(10000):
        dd.append(st.mean(per[rng.choice(ts)] for _ in ts))
    dd.sort(); print(f"   Lex(E_obj,F) - F: {st.mean(per.values()):+.3f} [{dd[250]:+.3f}, {dd[9750]:+.3f}]")
    covd = [x for x in flat if x["obj_cov"]]
    if covd:
        print(f"   on items with objective evidence ({len(covd)}): E_obj {st.mean(x['Eo'] for x in covd):.3f}  F {st.mean(x['F'] for x in covd):.3f}")


def main():
    for k, n in (("DV", "Verified 92 (dev)"), ("DP", "Pro test 80 (dev)")):
        report(n, load(k))


if __name__ == "__main__":
    main()
