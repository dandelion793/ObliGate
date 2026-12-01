"""Phase 2A addendum D (exploratory diagnostics; PLAN_phase2a.md). Offline, zero LLM cost.
D1 controlled enrichment (Mantel-Haenszel), D2 group-oracle recovery/compression, D3 common-baseline bottleneck by k,
D4 F6 feature ablation. Usage (from leakfree_v2): VERIFIED=1 python3 m4/phase2a_diag.py
"""
from __future__ import annotations

import json
import random
import statistics as st
from collections import defaultdict

import numpy as np

import phase2a as A
import utility_phase1 as U
from v2_eval import select

R = U.R; EPS = 1e-12


def mh(tables):
    """tables: list of (w, a, b, c, d) per stratum -> MH odds ratio."""
    num = den = 0.0
    for w, a, b, c, d in tables:
        n = a + b + c + d
        if n:
            num += w * a * d / n; den += w * b * c / n
    return num / den if den else float("nan")


def boot_or(by_task, seed):
    ts = list(by_task); rng = random.Random(seed); bs = []
    for _ in range(1000):
        x = mh([tb for t in (rng.choice(ts) for _ in ts) for tb in by_task[t]])
        if x == x:
            bs.append(x)
    bs.sort()
    return mh([tb for t in ts for tb in by_task[t]]), (bs[int(0.025 * len(bs))] if bs else float("nan")), (bs[max(int(0.975 * len(bs)) - 1, 0)] if bs else float("nan"))


def d1(data):
    out = {}
    for n, D in data.items():
        for g in ("A1", "A2", "A3"):
            for level in (("unit", "group", "group+tag") if g == "A1" else ("unit",)):
                by_task = defaultdict(list)
                for T in D:
                    w = 1 / len(T["subs"])
                    for pi, S in enumerate(T["subs"]):
                        us = A.seps(T, S); Sset = set(S); lab = T["lab"]
                        if not us:
                            continue
                        gs = A.groups_of(us, S, g); size = {}
                        for G in gs:
                            for i in G:
                                size[i] = len(G)
                        cells = defaultdict(lambda: [0, 0, 0, 0])
                        if level == "unit":
                            for i, u in enumerate(us):
                                err = any(lab[c] for c in u[2] & Sset); dup = size[i] >= 2
                                key = (len(u[2] & Sset), u[0])
                                cells[key][(0 if err else 1) if dup else (2 if err else 3)] += 1
                        else:
                            for G in gs:
                                u = us[G[0]]; err = any(lab[c] for c in u[2] & Sset); dup = len(G) >= 2
                                sets = {us[i][0] for i in G}; set_ = sets.pop() if len(sets) == 1 else "mixed"
                                key = (len(u[2] & Sset), set_)
                                if level == "group+tag":
                                    key += (any(us[i][5] == "PRESERVE" for i in G),)
                                cells[key][(0 if err else 1) if dup else (2 if err else 3)] += 1
                        for key, (a, b, c, d) in cells.items():
                            by_task[T["t"]].append((w, a, b, c, d))
                o, lo, hi = boot_or(by_task, f"d1-{n}-{g}-{level}")
                out[f"{n}|{g}|{level}"] = [o, lo, hi]
    return out


def d2(data):
    out = {}
    for n, D in data.items():
        per = []; uu = g1 = g2 = 0.0
        for T in D:
            xs = []
            for S in T["subs"]:
                lab = {c: T["lab"][c] for c in S}; J = {c: T["J"][c] for c in S}; us = A.seps(T, S)
                r3 = select(A.rule_E("R3", U.E_of(us, S), J, S), lab, S)
                if not us:
                    xs.append((r3, r3, r3, 0, 0, 0)); continue
                vec = lambda G: tuple(sum(c in us[i][2] for i in G) for c in S)
                gA1 = A.groups_of(us, S, "A1"); gA2 = A.groups_of(us, S, "A2")
                xs.append((r3, A.best_over(A.reach_counts(us, S), S, J, lab, "R3"),
                           A.best_over(A.reach_groups([vec(G) for G in gA1]), S, J, lab, "R3"), len(us), len(gA1), len(gA2)))
            m = [st.mean(x[i] for x in xs) for i in range(6)]
            per.append(m); uu += m[3]; g1 += m[4]; g2 += m[5]
        R3, G2x, G2g = (st.mean(p[i] for p in per) for i in range(3))
        rec_t = [(p[2] - p[0]) / (p[1] - p[0]) for p in per if p[1] - p[0] > EPS]
        out[n] = {"recovery_collection": (G2g - R3) / (G2x - R3) if G2x > R3 else None,
                  "recovery_task_median": st.median(rec_t) if rec_t else None, "tasks_with_headroom": len(rec_t),
                  "compression_A1": 1 - g1 / uu if uu else None, "compression_A2": 1 - g2 / uu if uu else None}
    return out


def d3(data):
    states = {}
    for T in data["Pro"]:
        lab0 = T["lab"]; C_ = [c for c in T["pool"] if lab0[c]]; W_ = [c for c in T["pool"] if not lab0[c]]
        if len(C_) < 3 or len(W_) < 3:
            continue
        rng = random.Random(f"comp-{T['t']}"); rng.shuffle(C_); rng.shuffle(W_); states[T["t"]] = {}
        for k in (1, 2, 3):
            rows = []
            for i in range(20):
                S = sorted({C_[(i * k + j) % len(C_)] for j in range(k)} | {W_[(i * (4 - k) + j) % len(W_)] for j in range(4 - k)})
                if len(S) != 4:
                    continue
                lab = {c: lab0[c] for c in S}; J = {c: T["J"][c] for c in S}; us = []
                for v in ("generic", "diff"):
                    varying, rws, base, ver = T["parts"][v]
                    for p in varying:
                        if p not in ver:
                            continue
                        o = {c: rws[c]["obs"][p]["out"] for c in S if rws[c]["status"] == "OK" and p in rws[c].get("obs", {})}
                        vv = {c: x in ver[p][0] for c, x in o.items()}
                        if len(set(vv.values())) >= 2:
                            us.append((v, p, frozenset(c for c in vv if not vv[c]), frozenset(c for c in vv if vv[c])))
                E = U.E_of(us, S)
                r = {rl: select(U.rule_scores(rl, E, J, S, us), lab, S) for rl in ("R1", "R2", "R3")}
                rc = A.reach_counts(us, S) if us else {tuple(0 for _ in S)}
                g2x = A.best_over(rc, S, J, lab, "R3"); e1x = A.best_over(rc, S, J, lab, "R1")
                rows.append((r["R3"], g2x, max(r.values()), max(r["R2"], g2x, e1x)))
            states[T["t"]][k] = [st.mean(x[i] for x in rows) for i in range(4)]
    ts = list(states); out = {}
    for k in (1, 2, 3):
        HE = [states[t][k][1] - states[t][k][0] for t in ts]; HF = [states[t][k][2] - states[t][k][0] for t in ts]
        D_ = [states[t][k][2] - states[t][k][1] for t in ts]; HJ = [states[t][k][3] - states[t][k][0] for t in ts]
        out[k] = {"H'_E": 100 * st.mean(HE), "H'_F": 100 * st.mean(HF), "G3-G2x": list(map(lambda x: 100 * x, A.boot(D_, f"d3-{k}"))),
                  "G4x-R3": 100 * st.mean(HJ)}
    dd = [(states[t][3][2] - states[t][3][1]) - (states[t][1][2] - states[t][1][1]) for t in ts]
    out["k3_minus_k1"] = list(map(lambda x: 100 * x, A.boot(dd, "d3-31")))
    out["monotone"] = out[1]["G3-G2x"][0] < out[2]["G3-G2x"][0] < out[3]["G3-G2x"][0]
    return out


def d4(data):
    C = list(data); pools = {n: [] for n in C}
    for n in C:
        for T in data[n]:
            w = 1 / len(T["subs"])
            for S in T["subs"]:
                lab = {c: T["lab"][c] for c in S}; J = T["J"]; us = A.seps(T, S); E = U.E_of(us, S)
                s4 = U.rule_scores("R4", E, J, S); s5 = U.rule_scores("R5", E, J, S)
                a4, a5 = select(s4, lab, S), select(s5, lab, S)
                fx = A.feats(T, S, us)  # [agree, Em, Jm, ngroups, maxshare, stable, ncls, poolsize]
                full = fx + [float(len(us))]
                pools[n].append((T["t"], w, full, a4, a5, U.top_set(s4) != U.top_set(s5)))
    sets = {"M0": [7, 8, 6], "M1": [0, 1, 2], "M2": [3, 4, 5], "M3": [0, 1, 2, 3, 4, 5], "M4": list(range(9))}
    out = {}
    for mname, idx in sets.items():
        res = {}
        for n in C:
            tr = [p for m in C if m != n for p in pools[m] if abs(p[3] - p[4]) > EPS]
            Xm = np.array([[p[2][i] for i in idx] for p in tr]); y = np.array([float(p[3] > p[4]) for p in tr]); w = np.array([p[1] for p in tr])
            pr = A.fit_lr(Xm, y, w)(np.array([[p[2][i] for i in idx] for p in pools[n]]))
            bt = defaultdict(list); dis = defaultdict(list); ben = har = 0.0; num = den = 0.0
            for p, q in zip(pools[n], pr):
                a = p[3] if q >= 0.5 else p[4]
                bt[p[0]].append(a)
                if p[5]:
                    dis[p[0]].append(a)
                ben += p[1] * max(a - p[3], 0); har += p[1] * max(p[3] - a, 0)
                num += p[1] * (a - p[3]); den += p[1] * (max(p[3], p[4]) - p[3])
            ntask = len(bt)
            res[n] = {"acc": st.mean(st.mean(v) for v in bt.values()),
                      "acc_disputed": st.mean(st.mean(v) for v in dis.values()) if dis else None,
                      "R4_disputed": st.mean(st.mean(p[3] for p in pools[n] if p[0] == t and p[5]) for t in dis) if dis else None,
                      "ben_vs_R4": ben / ntask, "har_vs_R4": har / ntask, "recovery": num / den if den else None}
        out[mname] = res
    return out


def main():
    data = {name: A.load(name, b, t, g, d, j) for name, role, b, t, g, d, j in U.COLL}
    rep, js = [], {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    js["D1"] = d1(data)
    P("# D1 controlled enrichment: Mantel-Haenszel OR of err for duplicate vs singleton (strata: task, pool, rejection-set size, probe set)")
    for k, (o, lo, hi) in js["D1"].items():
        P(f"  {k:40s} OR {o:.2f} [{lo:.2f}, {hi:.2f}]")
    js["D2"] = d2(data)
    P("\n# D2 group oracle recovery and compression")
    for n, v in js["D2"].items():
        P(f"  {n:15s} " + "  ".join(f"{k} {x:.2f}" if isinstance(x, float) else f"{k} {x}" for k, x in v.items()))
    js["D3"] = d3(data)
    P("\n# D3 Pro recomposition, common baseline R3: H'_E = G2x-R3, H'_F = G3-R3, G3-G2x (pp)")
    for k in (1, 2, 3):
        v = js["D3"][k]
        P(f"  k={k}: H'_E {v[chr(72) + chr(39) + '_E']:+.1f}  H'_F {v[chr(72) + chr(39) + '_F']:+.1f}  G3-G2x {v['G3-G2x'][0]:+.1f} "
          f"[{v['G3-G2x'][1]:+.1f}, {v['G3-G2x'][2]:+.1f}]  G4x-R3 {v['G4x-R3']:+.1f}")
    P(f"  (G3-G2x) k=3 minus k=1: {js['D3']['k3_minus_k1'][0]:+.1f} [{js['D3']['k3_minus_k1'][1]:+.1f}, {js['D3']['k3_minus_k1'][2]:+.1f}]; monotone {js['D3']['monotone']}")
    js["D4"] = d4(data)
    P("\n# D4 F6 ablation (LOCO logistic regression choosing R4 vs R5)")
    fm = lambda x, f: "na" if x is None else format(x, f)
    for m, res in js["D4"].items():
        P(f"  {m}: " + "  ".join(f"{n[:9]} acc {fm(v['acc'], '.3f')} disputed {fm(v['acc_disputed'], '.3f')} (R4 {fm(v['R4_disputed'], '.3f')}) "
                                 f"ben/har {fm(v['ben_vs_R4'], '.3f')}/{fm(v['har_vs_R4'], '.3f')} rec {fm(v['recovery'], '+.2f')}" for n, v in res.items()))
    (R / "phase2a_diag.txt").write_text("\n".join(rep) + "\n")
    (R / "phase2a_diag.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
