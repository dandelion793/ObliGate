"""v5.8b offline analyses (obligate_experiments/PLAN_v58b_offline.md). Zero LLM calls.
O5 state-dependent utility (S0 review only, S1 review + generic units, S2 leave-one-out from all units);
O6 joint task-level distribution of excess helpfulness and excess utility; O7 exact two-step break-even.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/v58b_offline.py
"""
from __future__ import annotations

import json
import statistics as st
from collections import defaultdict
from itertools import combinations

import numpy as np

import utility_phase1 as U
import phase2a as PA
import crossmethod as CM
from dev_adjudication_eval import fuse
from v2_eval import select
from v3_eval import rows_by_task, verdicts
from v58_offline import hx, part_expect

R = U.R


def boot(xs, seed, n=10000):
    a = np.array(xs, float); rng = np.random.default_rng(seed)
    b = a[rng.integers(0, len(a), (n, len(a)))].mean(1)
    return [float(a.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def acc(E, J, lab, S):
    return select(U.rule_scores("R3", E, J, S), lab, S)


def minus(E, rej):
    E2 = dict(E)
    for c in rej:
        E2[c] -= 1
    return E2


def unit_info(src, T, u, S):
    """-> (rejected set within S, list of partition-matched random rejected sets) or None."""
    if src == "OG":
        o = {c: u[4].get(c) for c in S if u[4].get(c) is not None}; acc_set = {c for c in o if c not in u[2]}
    else:
        ok = [c for c in S if T["tg"]["status"].get(c) == "OK"]
        o = {c: ("A" if c in u[3] else "R") for c in ok}; acc_set = {c for c in ok if c in u[3]}
    cands = sorted(o)
    if len(cands) < 2:
        return None
    cls = defaultdict(list)
    for c in cands:
        cls[o[c]].append(c)
    keys = list(cls); na = len({o[c] for c in acc_set})
    rp = [{c for k in keys if k not in s for c in cls[k]} for s in combinations(keys, na)]
    return u[2] & set(S), rp


# ------------------------------------------------------------------ O5
def O5(P, js, pertask_s0):
    og = {name: PA.load(name, b, t, g, d, j) for name, role, b, t, g, d, j in U.COLL}
    tg = CM.load_all(); out = {}
    for src, data in (("OG", og), ("TG", tg)):
        for name, D in data.items():
            acc_t = {s: defaultdict(lambda: np.zeros(2)) for s in ("S0", "S1", "S2")}; cnt = {s: defaultdict(float) for s in acc_t}
            pair = {"S1": defaultdict(lambda: np.zeros(2)), "S2": defaultdict(lambda: np.zeros(2))}; pc = {"S1": defaultdict(float), "S2": defaultdict(float)}
            for T in D:
                t = T["t"]; w = 1 / len(T["subs"])
                for S in T["subs"]:
                    lab = {c: T["lab"][c] for c in S}; J = T["J"]
                    if src == "OG":
                        us = [u for u in T["units"] if U.sep_in(u, S)]; base = {c: 0 for c in S}
                    else:
                        us = [u for u in T["tg"]["units"] if CM.sep(u, S)]; base = CM.base_of(T["tg"], S, len(T["tg"]["units"]))
                    info = [unit_info(src, T, u, S) for u in us]
                    a_j = acc(base, J, lab, S)
                    Eall = dict(base)
                    for u in us:
                        Eall = minus(Eall, u[2] & set(S))
                    a_all = acc(Eall, J, lab, S)
                    if src == "OG":
                        Egen = dict(base)
                        for u in us:
                            if u[0] == "generic":
                                Egen = minus(Egen, u[2] & set(S))
                        a_gen = acc(Egen, J, lab, S)
                    for u, inf in zip(us, info):
                        if inf is None:
                            continue
                        rej, rp = inf
                        s0 = acc(minus(base, rej), J, lab, S) - a_j
                        s0r = st.mean(acc(minus(base, r), J, lab, S) - a_j for r in rp)
                        acc_t["S0"][t] += w * np.array([s0, s0 - s0r]); cnt["S0"][t] += w
                        # S2 leave-one-out
                        Eloo = dict(Eall)
                        for c in rej:
                            Eloo[c] += 1
                        a_loo = acc(Eloo, J, lab, S)
                        s2 = a_all - a_loo; s2r = st.mean(acc(minus(Eloo, r), J, lab, S) - a_loo for r in rp)
                        acc_t["S2"][t] += w * np.array([s2, s2 - s2r]); cnt["S2"][t] += w
                        pair["S2"][t] += w * np.array([s0 - s0r, s2 - s2r]); pc["S2"][t] += w
                        if src == "OG" and u[0] == "diff":
                            s1 = acc(minus(Egen, rej), J, lab, S) - a_gen
                            s1r = st.mean(acc(minus(Egen, r), J, lab, S) - a_gen for r in rp)
                            acc_t["S1"][t] += w * np.array([s1, s1 - s1r]); cnt["S1"][t] += w
                            pair["S1"][t] += w * np.array([s0 - s0r, s1 - s1r]); pc["S1"][t] += w
            res = {}
            for s in acc_t:
                ts = [t for t in cnt[s] if cnt[s][t] > 0]
                if not ts:
                    continue
                x = [acc_t[s][t] / cnt[s][t] for t in ts]
                res[s] = {"tasks": len(ts), "observed": boot([v[0] for v in x], 51), "excess_part": boot([v[1] for v in x], 52)}
                if s == "S0":
                    for t, v in zip(ts, x):
                        pertask_s0.setdefault(f"{src}|{name}", {})[t] = float(v[1])
            for s in pair:
                ts = [t for t in pc[s] if pc[s][t] > 0]
                if ts:
                    res[f"{s}-S0"] = {"tasks": len(ts), "excess_diff": boot([(pair[s][t][1] - pair[s][t][0]) / pc[s][t] for t in ts], 53)}
            out[f"{src}|{name}"] = res
            line = f"O5 {src} {name:15s}"
            for s in ("S0", "S1", "S2"):
                if s in res:
                    e = res[s]["excess_part"]; o = res[s]["observed"]
                    line += f" | {s} (n={res[s]['tasks']}) obs {100 * o[0]:+.1f}, excess {100 * e[0]:+.1f} [{100 * e[1]:+.1f}, {100 * e[2]:+.1f}]"
            for s in ("S1-S0", "S2-S0"):
                if s in res:
                    e = res[s]["excess_diff"]; line += f" | {s} {100 * e[0]:+.1f} [{100 * e[1]:+.1f}, {100 * e[2]:+.1f}]"
            P(line)
    js["O5"] = out


# ------------------------------------------------------------------ O6
def excess_helpful_per_task():
    from rq1_main import COLL
    out = {}
    for name, role, balanced, tasks, gen, diff, judge in COLL:
        q = {"generic": rows_by_task(gen[1], False), "diff": rows_by_task(diff[1], False)}; runs = {"generic": gen[0], "diff": diff[0]}
        ex = {}
        for t in tasks:
            s = np.zeros(4)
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
                    a = {c: x in ver[p][0] for c, x in o.items()}
                    if len(set(a.values())) < 2:
                        continue
                    h, x = hx([c for c in o if not a[c]], lab, sorted(o)); eh, ex_ = part_expect(o, a, lab)
                    s += np.array([h, x, eh, ex_])
            if s[0] + s[1] > 0 and s[2] + s[3] > 0:
                ex[t] = s[0] / (s[0] + s[1]) - s[2] / (s[2] + s[3])
        out[name] = ex
    return out


def O6(P, js, pertask_s0):
    exh = excess_helpful_per_task(); p1 = json.load(open(R / "utility_phase1.json")); out = {}
    for name in ("Pro", "Verified dev", "Verified fresh", "DeepSWE"):
        u = pertask_s0.get(f"OG|{name}", {}); h = exh[name]; ts = sorted(set(u) & set(h))
        H = np.array([h[t] for t in ts]); Uu = np.array([u[t] for t in ts])
        rng = np.random.default_rng(61); idx = rng.integers(0, len(ts), (10000, len(ts)))
        bh = H[idx].mean(1); bu = Uu[idx].mean(1)
        quad = {"h+u+": float(np.mean((bh > 0) & (bu > 0))), "h+u-": float(np.mean((bh > 0) & (bu <= 0))),
                "h-u+": float(np.mean((bh <= 0) & (bu > 0))), "h-u-": float(np.mean((bh <= 0) & (bu <= 0)))}
        tq = {"h+u+": int(np.sum((H > 0) & (Uu > 0))), "h+u-": int(np.sum((H > 0) & (Uu <= 0))),
              "h-u+": int(np.sum((H <= 0) & (Uu > 0))), "h-u-": int(np.sum((H <= 0) & (Uu <= 0)))}
        pt = p1[name]["exp1"]["per_task"]
        good = [i for i, t in enumerate(ts) if pt[t]["R2"] - pt[t]["Random"] > 1e-12]; bad = [i for i in range(len(ts)) if i not in good]
        strat = {}
        if good and bad:
            g = Uu[good]; b = Uu[bad]; rg = np.random.default_rng(62)
            dif = [g[rg.integers(0, len(g), len(g))].mean() - b[rg.integers(0, len(b), len(b))].mean() for _ in range(10000)]
            strat = {"J_above_random": [len(good)] + boot(g, 63), "J_not_above": [len(bad)] + boot(b, 64),
                     "diff": [float(g.mean() - b.mean()), float(np.percentile(dif, 2.5)), float(np.percentile(dif, 97.5))]}
        out[name] = {"tasks": len(ts), "helpful": [float(H.mean()), float(np.percentile(bh, 2.5)), float(np.percentile(bh, 97.5))],
                     "utility": [float(Uu.mean()), float(np.percentile(bu, 2.5)), float(np.percentile(bu, 97.5))],
                     "corr_boot_means": float(np.corrcoef(bh, bu)[0, 1]), "quadrant_resamples": quad, "quadrant_tasks": tq, "strata": strat}
        o = out[name]
        P(f"O6 {name:15s} tasks {len(ts)}: excess helpful {100 * o['helpful'][0]:+.1f} [{100 * o['helpful'][1]:+.1f}, {100 * o['helpful'][2]:+.1f}], "
          f"excess utility {100 * o['utility'][0]:+.1f} [{100 * o['utility'][1]:+.1f}, {100 * o['utility'][2]:+.1f}]; resample quadrants {quad}; tasks {tq}")
        if strat:
            P(f"     strata: J above random n={strat['J_above_random'][0]} utility {100 * strat['J_above_random'][1]:+.1f} "
              f"[{100 * strat['J_above_random'][2]:+.1f}, {100 * strat['J_above_random'][3]:+.1f}]; not above n={strat['J_not_above'][0]} "
              f"{100 * strat['J_not_above'][1]:+.1f} [{100 * strat['J_not_above'][2]:+.1f}, {100 * strat['J_not_above'][3]:+.1f}]; "
              f"diff {100 * strat['diff'][0]:+.1f} [{100 * strat['diff'][1]:+.1f}, {100 * strat['diff'][2]:+.1f}]")
    js["O6"] = out


# ------------------------------------------------------------------ O7
def step(E, J, lab, S, kind, placement):
    K = [c for c in S if lab[c] == (kind == "C")]
    if placement == "random":
        return [(1 / len(K), minus(E, [c])) for c in K]
    F = fuse(E, J); m = max(F.values()); top = [c for c in S if F[c] == m]; outl = []
    for l in top:
        if l in K:
            outl.append((1 / len(top), minus(E, [l])))
        else:
            outl += [(1 / len(top) / len(K), minus(E, [c])) for c in K]
    return outl


def two_step_D(S, lab, J, E, placement):
    a0 = select(fuse(E, J), lab, S); D = {}
    for k1 in "WC":
        for k2 in "WC":
            v = 0.0
            for p1, E1 in step(E, J, lab, S, k1, placement):
                for p2, E2 in step(E1, J, lab, S, k2, placement):
                    v += p1 * p2 * (select(fuse(E2, J), lab, S) - a0)
            D[k1 + k2] = v
    return D


def roots(D):
    a = D["WW"] - D["WC"] - D["CW"] + D["CC"]; b = D["WC"] + D["CW"] - 2 * D["CC"]; c = D["CC"]
    if abs(a) < 1e-12 and abs(b) < 1e-12:
        return []
    r = np.roots([a, b, c]) if abs(a) >= 1e-12 else np.array([-c / b])
    return sorted(float(x.real) for x in np.atleast_1d(r) if abs(x.imag) < 1e-12 and -1e-9 <= x.real <= 1 + 1e-9)


def O7(P, js):
    res = {}
    for name, role, b, t, g, d, j in U.COLL:
        if name == "DeepSWE":
            continue
        Dc = U.load_collection(b, t, g, d, j)
        items = {T["t"]: U.be_items(name, T) for T in Dc}
        for k in (1, 2, 3):
            for pl in ("random", "leader"):
                per = []
                for tt, v in items.items():
                    if k not in v or not v[k]:
                        continue
                    Ds = [two_step_D(S, lab, J, E, pl) for S, lab, J, E in v[k]]
                    per.append({x: st.mean(D[x] for D in Ds) for x in ("WW", "WC", "CW", "CC")})
                M = {x: st.mean(p[x] for p in per) for x in per[0]}; r = roots(M)
                rng = np.random.default_rng(71); bs = []
                arr = np.array([[p[x] for x in ("WW", "WC", "CW", "CC")] for p in per])
                for _ in range(2000):
                    mm = arr[rng.integers(0, len(per), len(per))].mean(0); rr = roots(dict(zip(("WW", "WC", "CW", "CC"), mm)))
                    if len(rr) == 1:
                        bs.append(rr[0])
                ci = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))] if len(r) == 1 and len(bs) > 100 else None
                res[f"{name}|{k}|{pl}"] = {"n": len(per), "D": M, "roots": r, "ci": ci, "boot_unique_share": len(bs) / 2000}
                P(f"O7 {name:15s} k={k} {pl:6s} (n={len(per)}): roots {['%.3f' % x for x in r]} CI {ci and ['%.2f' % x for x in ci]}; "
                  f"D WW {100 * M['WW']:+.1f} WC {100 * M['WC']:+.1f} CW {100 * M['CW']:+.1f} CC {100 * M['CC']:+.1f} pp")
    js["O7"] = res


def main():
    rep, js, s0 = [], {}, {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    for f in (lambda P, js: O7(P, js), lambda P, js: O5(P, js, s0), lambda P, js: O6(P, js, s0)):
        f(P, js)
        (R / "v58b_offline.txt").write_text("\n".join(rep) + "\n"); (R / "v58b_offline.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
