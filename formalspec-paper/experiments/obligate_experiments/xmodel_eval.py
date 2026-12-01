"""Cross-model component swap, feasibility cohort (obligate_experiments/PLAN_xmodel.md). Offline evaluation.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/xmodel_eval.py
"""
from __future__ import annotations

import json
import statistics as st
from collections import defaultdict

import numpy as np

import rq1_main as RQ
import utility_phase1 as U
import phase2a as PA
from v3_eval import X, rows_by_task, verdicts
from v58_offline import hx, part_expect
from v58b_offline import acc, minus, unit_info

O = X / "xmodel"; R = U.R
COLS = {
    "Pro": dict(balanced=True, tasks=json.load(open(O / "tasks_pro.json")),
                runs=(X / "m4_decisive/run", X / "v3_dev/run_diff_pro"),
                qwen=(X / "m4_decisive/test_oracle.jsonl", X / "v3_dev/oracle_diff_pro.jsonl", X / "m4_decisive/test_judge.jsonl"),
                glm=(O / "pro_oracle_generic.jsonl", O / "pro_oracle_diff.jsonl", O / "pro_judge.jsonl")),
    "Verified fresh": dict(balanced=False, tasks=json.load(open(O / "tasks_vf.json")),
                           runs=(X / "v3_frozen/run_generic", X / "v3_frozen/run_diff"),
                           qwen=(X / "v3_frozen/pooled68/oracle_generic.jsonl", X / "v3_frozen/pooled68/oracle_diff.jsonl", X / "v3_frozen/pooled68/judge.jsonl"),
                           glm=(O / "vf_oracle_generic.jsonl", O / "vf_oracle_diff.jsonl", O / "vf_judge.jsonl")),
}
ARMS = {"M0": ("qwen", "qwen"), "M1": ("glm", "qwen"), "M2": ("qwen", "glm"), "M3": ("glm", "glm")}


def boot(xs, seed=0, n=10000):
    a = np.array(xs, float); rng = np.random.default_rng(seed)
    b = a[rng.integers(0, len(a), (n, len(a)))].mean(1)
    return [float(a.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def rows(f):
    return [json.loads(l) for l in open(f)] if f.exists() else []


def complete_tasks(c):
    ok = []; why = {}
    for t in c["tasks"]:
        bad = []
        for i, v in enumerate(("generic", "diff")):
            q = {r["probe"] for r in rows(c["qwen"][i]) if r["instance_id"] == t}
            g = {r["probe"]: r for r in rows(c["glm"][i]) if r["instance_id"] == t}
            if not q <= set(g):
                bad.append(f"checker {v}: {len(q - set(g))} probes missing")
        qj = {r["cid"] for r in rows(c["qwen"][2]) if r["instance_id"] == t and r.get("p_correct") is not None}
        gj = {r["cid"] for r in rows(c["glm"][2]) if r["instance_id"] == t and r.get("p_correct") is not None}
        if not qj <= gj:
            bad.append(f"review: {len(qj - gj)} candidates missing")
        if bad:
            why[t] = bad
        else:
            ok.append(t)
    return ok, why


def files(c, arm):
    ch, rv = ARMS[arm]
    return (c["runs"][0], c[ch][0]), (c["runs"][1], c[ch][1]), c[rv][2]


def excess_helpful(c, tasks, chk):
    oq = {"generic": rows_by_task(c[chk][0], False), "diff": rows_by_task(c[chk][1], False)}; out = {}
    for t in tasks:
        s = np.zeros(4)
        for i, v in enumerate(("generic", "diff")):
            pd = c["runs"][i] / "tasks" / t / "probes"
            varying, rws, base, ver = verdicts(pd, oq[v].get(t, {}), 0)
            pool = sorted(x for x in rws if x[0] in "cw" and x[1:].isdigit() and int(x[1:]) < 8) if c["balanced"] else sorted(rws)
            lab = {x: rws[x]["label"] for x in pool}
            for p in varying:
                if p not in ver:
                    continue
                o = {x: rws[x]["obs"][p]["out"] for x in pool if rws[x]["status"] == "OK" and p in rws[x].get("obs", {})}
                a = {x: y in ver[p][0] for x, y in o.items()}
                if len(set(a.values())) < 2:
                    continue
                h, x_ = hx([x for x in o if not a[x]], lab, sorted(o)); eh, ex = part_expect(o, a, lab)
                s += np.array([h, x_, eh, ex])
        out[t] = (s[0] / (s[0] + s[1]) - s[2] / (s[2] + s[3])) if s[0] + s[1] > 0 and s[2] + s[3] > 0 else None
    return out


def excess_utility(name, c, tasks, arm):
    g, d, j = files(c, arm)
    D = PA.load(name, c["balanced"], tasks, g, d, j); out = {}
    for T in D:
        num = np.zeros(2); w = 1 / len(T["subs"]); cnt = 0.0
        for S in T["subs"]:
            lab = {x: T["lab"][x] for x in S}; J = T["J"]; base = {x: 0 for x in S}
            us = [u for u in T["units"] if U.sep_in(u, S)]; a_j = acc(base, J, lab, S)
            for u in us:
                inf = unit_info("OG", T, u, S)
                if inf is None:
                    continue
                rej, rp = inf
                s0 = acc(minus(base, rej), J, lab, S) - a_j
                s0r = st.mean(acc(minus(base, r), J, lab, S) - a_j for r in rp)
                num += w * np.array([s0, s0 - s0r]); cnt += w
        out[T["t"]] = (num / cnt).tolist() if cnt else None
    return out


def main():
    rep, js = [], {}; P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    pooled = defaultdict(list)
    for name, c in COLS.items():
        ok, why = complete_tasks(c)
        P(f"== {name}: {len(ok)}/{len(c['tasks'])} tasks complete in all arms; dropped {why}")
        per = {}
        for arm in ARMS:
            g, d, j = files(c, arm)
            per[arm] = RQ.per_task(c["balanced"], ok, g, d, j)[0]
        ts = [t for t in ok if all(t in per[a] for a in ARMS)]
        res = {"tasks": ts, "dropped": why, "acc": {}, "diff": {}}
        for arm in ARMS:
            res["acc"][arm] = {k: st.mean(per[arm][t][k] for t in ts) for k in ("Random", "J", "E_union", "F(E_union,J)")}
        def pt(f):
            return [f(t) for t in ts]
        D = {"J: M2-M0": pt(lambda t: per["M2"][t]["J"] - per["M0"][t]["J"]),
             "E_union: M1-M0": pt(lambda t: per["M1"][t]["E_union"] - per["M0"][t]["E_union"]),
             "F: M1-M0 (checker swap)": pt(lambda t: per["M1"][t]["F(E_union,J)"] - per["M0"][t]["F(E_union,J)"]),
             "F: M2-M0 (review swap)": pt(lambda t: per["M2"][t]["F(E_union,J)"] - per["M0"][t]["F(E_union,J)"]),
             "F: M3-M0 (both)": pt(lambda t: per["M3"][t]["F(E_union,J)"] - per["M0"][t]["F(E_union,J)"]),
             "F-J under Qwen review (M0)": pt(lambda t: per["M0"][t]["F(E_union,J)"] - per["M0"][t]["J"]),
             "F-J under GLM review (M2)": pt(lambda t: per["M2"][t]["F(E_union,J)"] - per["M2"][t]["J"]),
             "interaction M3-M2-M1+M0": pt(lambda t: per["M3"][t]["F(E_union,J)"] - per["M2"][t]["F(E_union,J)"] - per["M1"][t]["F(E_union,J)"] + per["M0"][t]["F(E_union,J)"])}
        for k, v in D.items():
            res["diff"][k] = boot(v, 1); pooled[k] += v
        P("   accuracy: " + "; ".join(f"{a} J {res['acc'][a]['J']:.3f} E {res['acc'][a]['E_union']:.3f} F {res['acc'][a]['F(E_union,J)']:.3f}" for a in ARMS)
          + f"; random {res['acc']['M0']['Random']:.3f}")
        for k, v in res["diff"].items():
            P(f"   {k:30s} {100 * v[0]:+.1f} pp [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]")
        # checker agreement and verdict quality
        chg = tot = 0
        for i in range(2):
            q = {(r["instance_id"], r["probe"]): set(r["checker_ok"]) for r in rows(c["qwen"][i]) if r["instance_id"] in ts}
            g = {(r["instance_id"], r["probe"]): set(r["checker_ok"]) for r in rows(c["glm"][i]) if r["instance_id"] in ts}
            for k_ in q:
                tot += 1; chg += q[k_] != g.get(k_)
        hq = excess_helpful(c, ts, "qwen"); hg = excess_helpful(c, ts, "glm")
        both = [t for t in ts if hq[t] is not None and hg[t] is not None]
        res["checker"] = {"probes": tot, "accepted_set_changed": chg, "tasks_with_helpful": len(both),
                          "excess_helpful_qwen": boot([hq[t] for t in both], 2) if both else None,
                          "excess_helpful_glm": boot([hg[t] for t in both], 3) if both else None,
                          "glm_minus_qwen": boot([hg[t] - hq[t] for t in both], 4) if both else None}
        cc = res["checker"]
        P(f"   checker: accepted set changed on {chg}/{tot} probes; task-weighted excess helpful ({len(both)} tasks) Qwen "
          f"{100 * cc['excess_helpful_qwen'][0]:+.1f}, GLM {100 * cc['excess_helpful_glm'][0]:+.1f}, GLM-Qwen {100 * cc['glm_minus_qwen'][0]:+.1f} "
          f"[{100 * cc['glm_minus_qwen'][1]:+.1f}, {100 * cc['glm_minus_qwen'][2]:+.1f}]" if both else f"   checker: changed {chg}/{tot}")
        res["utility"] = {}
        for arm in ARMS:
            u = excess_utility(name, c, ts, arm); vals = [u[t][1] for t in ts if u.get(t) is not None]
            res["utility"][arm] = {"tasks": len(vals), "excess": boot(vals, 5) if vals else None}
            if vals:
                e = res["utility"][arm]["excess"]
                P(f"   excess utility (single verdict, review-only state) {arm}: {100 * e[0]:+.1f} pp [{100 * e[1]:+.1f}, {100 * e[2]:+.1f}] ({len(vals)} tasks)")
        js[name] = res
    js["pooled"] = {k: boot(v, 6) for k, v in pooled.items()}
    P("== pooled (both collections)")
    for k, v in js["pooled"].items():
        P(f"   {k:30s} {100 * v[0]:+.1f} pp [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]")
    (R / "xmodel.txt").write_text("\n".join(rep) + "\n"); (R / "xmodel.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
