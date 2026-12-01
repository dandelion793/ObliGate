"""Supplementary 2: evidence utility analysis (plan: obligate_experiments/PLAN_evidence_utility.md). Offline.
Usage: VERIFIED=1 python3 m4/evidence_utility.py
"""
from __future__ import annotations

import hashlib
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import CONTESTED, X, rows_by_task, score, verdicts  # noqa: E402

V = X / "v3_dev"; EF = X / "obligate_experiments/efcs"; OB = X / "obligate_experiments"


def base_E(sets, t):
    E = None; rows0 = None
    for run, q in sets:
        varying, rows, base, ver = verdicts(run / "tasks" / t / "probes", q.get(t, {}), 0)
        rows0 = rows0 or rows; S = sorted(rows); lab = {c: rows[c]["label"] for c in S}
        e = score(S, rows, varying, ver, lab)[0]
        E = e if E is None else {c: E[c] + e[c] for c in E}
    return E, rows0


def units(name, run, q, t):
    varying, rows, base, ver = verdicts(run / "tasks" / t / "probes", q.get(t, {}), 0)
    out = []
    for p, (acc, kind) in ver.items():
        o = {c: rows[c]["obs"][p]["out"] for c in rows if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
        rej = {c for c, x in o.items() if x not in acc}
        if not rej or len(rej) == len(o):
            continue
        out.append({"id": f"{name}|{t}|{p}", "task": t, "rej": rej, "kind": kind})
    return out


def sel_set(E, J):
    F = fuse(E, J); m = max(F.values()); return {c for c in F if F[c] == m}


def analyse(title, tasks, base_sets, add_name, add_run, add_oracle, judge, attr):
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    bq = [(r, rows_by_task(o, False)) for r, o in base_sets]
    aq = rows_by_task(add_oracle, False)
    B, J, L, U = {}, {}, {}, []
    for t in tasks:
        E, rows = base_E(bq, t); S = sorted(E)
        B[t] = E; L[t] = {c: rows[c]["label"] for c in S}; J[t] = {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in S}
        U += units(add_name, add_run, aq, t)
    types = Counter(); changed = Counter(); cats = Counter()
    for u in U:
        lab = L[u["task"]]; rc = sum(lab.get(c, 0) for c in u["rej"]); rw = len(u["rej"]) - rc
        u["type"] = "correct-elimination" if rw and not rc else ("false-elimination" if rc and not rw else "mixed")
        E2 = {c: B[u["task"]][c] - (c in u["rej"]) for c in B[u["task"]]}
        before = select(fuse(B[u["task"]], J[u["task"]]), lab, sorted(lab)); after = select(fuse(E2, J[u["task"]]), lab, sorted(lab))
        u["delta"] = after - before
        u["changes"] = sel_set(E2, J[u["task"]]) != sel_set(B[u["task"]], J[u["task"]])
        types[u["type"]] += 1; changed[(u["type"], u["changes"])] += 1
        if u["id"] in attr:
            cats[(u["type"], attr[u["id"]])] += 1
    def acc_with(subset):
        E = {t: dict(B[t]) for t in tasks}
        for u in subset:
            for c in u["rej"]:
                E[u["task"]][c] -= 1
        return st.mean(select(fuse(E[t], J[t]), L[t], sorted(L[t])) for t in tasks)
    order = sorted(U, key=lambda u: hashlib.sha256(u["id"].encode()).hexdigest())
    curve = {f"{int(f * 100)}%": round(acc_with(order[:round(f * len(order))]), 3) for f in (0, .25, .5, .75, 1)}
    print(f"\n== {title}: tasks {len(tasks)}, added separating verdicts {len(U)}")
    print(f"   unit types: {dict(types)}")
    for ty in ("correct-elimination", "false-elimination", "mixed"):
        us = [u for u in U if u["type"] == ty]
        if us:
            print(f"   {ty:20s} n={len(us):3d}  changes selection alone {sum(u['changes'] for u in us):3d}  "
                  f"mean accuracy change when added alone {st.mean(u['delta'] for u in us):+.3f}")
    print(f"   stepwise injection (hash order) accuracy: {curve}")
    print(f"   all added {acc_with(U):.3f}; only correct-elimination {acc_with([u for u in U if u['type'] == 'correct-elimination']):.3f}; "
          f"only false-elimination {acc_with([u for u in U if u['type'] == 'false-elimination']):.3f}; "
          f"without false-elimination {acc_with([u for u in U if u['type'] != 'false-elimination']):.3f}")
    if cats:
        print(f"   label-blind attribution of wrong added verdicts (classifiers agreed): {dict(cats)}")
    per_type = {}
    for ty in ("correct-elimination", "false-elimination", "mixed"):
        us = [u for u in U if u["type"] == ty]
        per_type[ty] = {"n": len(us), "changes": sum(u["changes"] for u in us), "mean_delta": st.mean(u["delta"] for u in us) if us else 0.0}
    return {"units": len(U), "types": dict(types), "curve": curve, "per_type": per_type, "base": curve["0%"],
            "all": acc_with(U), "only_correct": acc_with([u for u in U if u["type"] == "correct-elimination"]),
            "without_false": acc_with([u for u in U if u["type"] != "false-elimination"])}


def main():
    attr = {}
    f = OB / "audits/attribution_blind/attribution_blind.jsonl"
    sys.path.insert(0, str(HERE))
    from attribution_blind import category
    for r in map(json.loads, open(f)):
        a, b = category(r["qwen-plus"], r), category(r["glm-5.1"], r)
        attr[r["id"].replace("EFCS_", "EFCS_")] = a if a == b else "unresolved"
    res = {}
    res["A"] = analyse("A: Verified 92, base Original, added S4", CONTESTED,
                       [(V / "run_generic", V / "oracle_generic.jsonl")], "S4", V / "run_diff", V / "oracle_diff.jsonl",
                       X / "m7_genreq_verified/judge.jsonl", attr)
    et = json.load(open(EF / "tasks.json"))
    base = [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")]
    for arm in ("B1", "B2"):
        res[arm] = analyse(f"B: EFCS 20 tasks, base Original+S4, added {arm}", et, base, f"EFCS_{arm}", EF / f"run_{arm}",
                           EF / f"oracle_{arm}.jsonl", X / "m7_genreq_verified/judge.jsonl", attr)
    (OB / "results/evidence_utility.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
