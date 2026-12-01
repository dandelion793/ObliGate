"""Phase 2A (obligate_experiments/PLAN_phase2a.md), offline, zero LLM cost.
A1 masking and enrichment vs matched random grouping; A2 training-free group scoring; A3 group-level oracles;
A4 composition and bottleneck on Pro recomposition; A5 simple adaptive fusion.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/phase2a.py [--quick]
"""
from __future__ import annotations

import json
import math
import random
import statistics as st
import sys
from collections import Counter, defaultdict

import numpy as np

import utility_phase1 as U
from dev_adjudication_eval import fuse
from v2_eval import select

R = U.R; X = U.X
QUICK = "--quick" in sys.argv
SECT = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--sections=")), ["a1", "a2", "a3", "a4", "a5"])
EPS = 1e-12
FUNCS = {"linear": lambda n: n, "cap": lambda n: min(n, 1), "log": lambda n: math.log2(1 + n), "sqrt": lambda n: math.sqrt(n)}
SCORE_RULES = ("R1", "R3", "R4", "R6")


# ------------------------------------------------------------------ data with grouping keys
def coverage(t):
    """probe -> frozenset of changed lines executed on any candidate (Verified dev only)."""
    cov = {}
    for v in ("generic", "diff"):
        f = X / "v3_dev" / f"trace_{v}" / f"{t}.jsonl"
        if not f.exists():
            return None
        recs = [json.loads(l) for l in open(f)]
        changed = {f"{fn}:{ln}" for r in recs for fn, ls in (r.get("changed") or {}).items() for ln in ls}
        for r in recs:
            for p, o in (r.get("obs") or {}).items():
                cov.setdefault((v, p), set()).update(x for x in (o.get("trace") or []) if x in changed)
    return {k: frozenset(s) for k, s in cov.items()}


def load(name, balanced, tasks, gen, diff, judge):
    D = U.load_collection(balanced, tasks, gen, diff, judge)
    for T in D:
        cov = coverage(T["t"]) if name == "Verified dev" else None
        us = []
        for (v, p, rej, acc) in T["units"]:
            rows, base = T["parts"][v][1], T["parts"][v][2]
            outs = {c: rows[c]["obs"][p]["out"] if rows[c]["status"] == "OK" and p in rows[c].get("obs", {}) else None for c in T["pool"]}
            tag = base[p]["tag"] if p in base else None
            cv = cov.get((v, p), frozenset()) if cov is not None else None
            us.append((v, p, rej, acc, outs, tag, cv))
        T["units"] = us
        if QUICK:
            T["subs"] = T["subs"][:8]
    return D[:8] if QUICK else D


def seps(T, S):
    return [u for u in T["units"] if U.sep_in(u, S)]


def gkey(u, S, g):
    if g == "A1":
        return frozenset(u[2] & set(S))
    if g == "A2":
        cls = defaultdict(set)
        for c in S:
            cls[u[4].get(c)].add(c)
        return frozenset(frozenset(b) for b in cls.values())
    if g == "A3":
        return u[5]
    if g == "A4":
        return u[6]
    raise ValueError(g)


def groups_of(us, S, g, rnd=None):
    """-> list of lists of unit indices."""
    d = defaultdict(list)
    for i, u in enumerate(us):
        d[gkey(u, S, g)].append(i)
    gs = list(d.values())
    if rnd is not None:
        sizes = sorted(len(x) for x in gs); idx = list(range(len(us))); rnd.shuffle(idx); out = []; k = 0
        for s in sizes:
            out.append(idx[k:k + s]); k += s
        gs = out
    return gs


def acc_units(rule, us, J, lab, S):
    return U.acc_rule(rule, us, J, lab, S)


# ------------------------------------------------------------------ A1
def a1_pool(T, S, rule, groupings, nrand):
    lab = {c: T["lab"][c] for c in S}; J = T["J"]; us = seps(T, S)
    if not us:
        return None
    af = acc_units(rule, us, J, lab, S)
    loo = [acc_units(rule, us[:i] + us[i + 1:], J, lab, S) - af for i in range(len(us))]
    err = [any(lab[c] for c in u[2] & set(S)) for u in us]
    corr = [bool(u[2] & set(S)) and not any(lab[c] for c in u[2] & set(S)) for u in us]
    res = {"n": len(us), "harm": sum(x > EPS for x in loo)}

    def stats(gs):
        go = [0.0] * len(us); size = [0] * len(us)
        for G in gs:
            keep = [u for i, u in enumerate(us) if i not in set(G)]
            d = acc_units(rule, keep, J, lab, S) - af
            for i in G:
                go[i] = d; size[i] = len(G)
        masked = [loo[i] <= EPS and go[i] > EPS for i in range(len(us))]
        mhelp = [corr[i] and loo[i] >= -EPS and go[i] < -EPS for i in range(len(us))]
        dup = [size[i] >= 2 for i in range(len(us))]
        bins = Counter(); binm = Counter()
        for i in range(len(us)):
            b = "1" if size[i] == 1 else ("2" if size[i] == 2 else ("3-4" if size[i] <= 4 else "5+"))
            bins[b] += 1; binm[b] += masked[i]
        return {"masked": sum(masked), "mhelp": sum(mhelp), "err_dup": sum(e and d for e, d in zip(err, dup)),
                "dup": sum(dup), "err_single": sum(e and not d for e, d in zip(err, dup)), "single": sum(not d for d in dup),
                "bins": dict(bins), "binm": dict(binm)}
    for g in groupings:
        if g == "A4" and us[0][6] is None:
            continue
        res[g] = stats(groups_of(us, S, g))
        rs = [stats(groups_of(us, S, g, random.Random(f"rg-{T['t']}-{'|'.join(S)}-{g}-{i}"))) for i in range(nrand)]
        res[g + "_rand"] = {k: (st.mean(r[k] for r in rs) if not isinstance(rs[0][k], dict) else {}) for k in rs[0]}
    return res


# ------------------------------------------------------------------ A2
def EG(us, S, g, f):
    if g is None or f == "linear":
        return U.E_of(us, S)
    E = {c: 0.0 for c in S}
    for G in groups_of(us, S, g):
        for c in S:
            n = sum(c in us[i][2] for i in G)
            if n:
                E[c] -= FUNCS[f](n)
    return E


def rule_E(rule, E, J, S):
    return U.rule_scores(rule, E, J, S)


# ------------------------------------------------------------------ A3 / exact oracles
def reach_groups(vecs):
    reach = {tuple(0 for _ in vecs[0])} if vecs else {()}
    for v in vecs:
        reach |= {tuple(a - b for a, b in zip(e, v)) for e in reach}
    return reach


def reach_counts(us, S):
    types = Counter(frozenset(u[2] & set(S)) for u in us)
    reach = {tuple(0 for _ in S)}
    for ty, m in types.items():
        ind = tuple(1 if c in ty else 0 for c in S)
        reach = {tuple(x - j * i for x, i in zip(e, ind)) for e in reach for j in range(m + 1)}
    return reach


def best_over(reach, S, J, lab, rule):
    return max(select(rule_E(rule, dict(zip(S, e)), J, S), lab, S) for e in reach)


# ------------------------------------------------------------------ A5 features
def feats(T, S, us):
    J = T["J"]; Jd = {c: J[c] for c in S}; E = U.E_of(us, S)
    sE = sorted(E.values(), reverse=True); sJ = sorted(Jd.values(), reverse=True)
    tE = U.top_set(E); tJ = U.top_set(Jd)
    gs = groups_of(us, S, "A1") if us else []
    t4 = U.top_set(U.rule_scores("R4", E, J, S))
    stable = 1.0
    for G in gs:
        keep = [u for i, u in enumerate(us) if i not in set(G)]
        if U.top_set(U.rule_scores("R4", U.E_of(keep, S), J, S)) != t4:
            stable = 0.0; break
    ncls = st.mean(len({u[4].get(c) for c in S}) for u in us) if us else 1.0
    return [float(bool(tE & tJ)), sE[0] - sE[1], (sJ[0] - sJ[1]) / 100.0, float(len(gs)),
            (max(len(G) for G in gs) / len(us)) if us else 0.0, stable, ncls, float(len(S))]


def fit_lr(Xm, y, w, l2=1.0, it=50):
    mu, sd = Xm.mean(0), Xm.std(0) + 1e-9; Z = np.hstack([np.ones((len(Xm), 1)), (Xm - mu) / sd]); b = np.zeros(Z.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-Z @ b)); g = Z.T @ (w * (p - y)) + l2 * np.r_[0, b[1:]]
        H = (Z * (w * p * (1 - p))[:, None]).T @ Z + l2 * np.diag(np.r_[0, np.ones(len(b) - 1)])
        b -= np.linalg.solve(H + 1e-9 * np.eye(len(b)), g)
    return lambda Xn: 1 / (1 + np.exp(-np.hstack([np.ones((len(Xn), 1)), (Xn - mu) / sd]) @ b))


# ------------------------------------------------------------------ helpers
def boot(xs, seed):
    rng = random.Random(seed); bs = sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(2000))
    return st.mean(xs), bs[50], bs[1949]


def ratio_boot(num_d, den_d, num_s, den_s, seed, tasks):
    """enrichment ratio P(err|dup)/P(err|single), task bootstrap; inputs are dicts task->count."""
    def r(ts):
        a, b, c, d = (sum(x[t] for t in ts) for x in (num_d, den_d, num_s, den_s))
        return (a / b) / (c / d) if b and d and c else float("nan")
    rng = random.Random(seed); bs = sorted(x for x in (r([rng.choice(tasks) for _ in tasks]) for _ in range(2000)) if x == x)
    return r(tasks), bs[int(0.025 * len(bs))] if bs else float("nan"), bs[int(0.975 * len(bs)) - 1] if bs else float("nan")


def main():
    rep, js = [], {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    p1 = json.load(open(R / "utility_phase1.json"))
    data = {name: load(name, b, t, g, d, j) for name, role, b, t, g, d, j in U.COLL}
    C = list(data)

    # ---------------- A1
    if "a1" in SECT:
        P("# A1: masking (LOO <= 0 and group-out > 0) and error enrichment, real vs matched random grouping")
        gate1 = {}
        for rule in ("R3", "R1", "R4", "R6"):
            for name in C:
                groupings = ["A1", "A2", "A3"] + (["A4"] if name == "Verified dev" else [])
                per = {}
                for T in data[name]:
                    rs = [r for r in (a1_pool(T, S, rule, groupings, 3 if QUICK else 10) for S in T["subs"]) if r]
                    if rs:
                        per[T["t"]] = rs
                ts = list(per)
                for g in groupings:
                    if not all(g in r for t in ts for r in per[t]):
                        continue
                    mr = {t: st.mean(r[g]["masked"] / r["n"] for r in per[t]) for t in ts}
                    mrr = {t: st.mean(r[g + "_rand"]["masked"] / r["n"] for r in per[t]) for t in ts}
                    mh = {t: st.mean(r[g]["mhelp"] / r["n"] for r in per[t]) for t in ts}
                    hr = {t: st.mean(r["harm"] / r["n"] for r in per[t]) for t in ts}
                    d, lo, hi = boot([mr[t] - mrr[t] for t in ts], f"a1-{name}-{g}-{rule}")
                    cnt = lambda key, rnd: {t: st.mean(r[g + ("_rand" if rnd else "")][key] for r in per[t]) for t in ts}
                    er, elo, ehi = ratio_boot(cnt("err_dup", 0), cnt("dup", 0), cnt("err_single", 0), cnt("single", 0), f"e-{name}-{g}-{rule}", ts)
                    err_, erlo, erhi = ratio_boot(cnt("err_dup", 1), cnt("dup", 1), cnt("err_single", 1), cnt("single", 1), f"er-{name}-{g}-{rule}", ts)
                    # difference of ratios by bootstrap
                    rng = random.Random(f"ed-{name}-{g}-{rule}"); diffs = []
                    for _ in range(1000):
                        smp = [rng.choice(ts) for _ in ts]
                        def rr(rnd):
                            a = sum(cnt("err_dup", rnd)[t] for t in smp); b = sum(cnt("dup", rnd)[t] for t in smp)
                            c = sum(cnt("err_single", rnd)[t] for t in smp); dd = sum(cnt("single", rnd)[t] for t in smp)
                            return (a / b) / (c / dd) if b and dd and c else float("nan")
                        x = rr(0) - rr(1)
                        if x == x:
                            diffs.append(x)
                    diffs.sort(); dlo = diffs[int(0.025 * len(diffs))] if diffs else float("nan")
                    bins = Counter(); binm = Counter()
                    for t in ts:
                        for r in per[t]:
                            for k, v in r[g]["bins"].items():
                                bins[k] += v / len(per[t]); binm[k] += r[g]["binm"].get(k, 0) / len(per[t])
                    pass_a = lo > 0; pass_b = dlo > 0
                    if rule == "R3":
                        gate1.setdefault(g, {})[name] = {"masked": st.mean(mr.values()), "masked_rand": st.mean(mrr.values()),
                                                         "diff_ci": [d, lo, hi], "enrich": [er, elo, ehi], "enrich_rand": [err_, erlo, erhi],
                                                         "enrich_diff_lo": dlo, "pass_a": pass_a, "pass_b": pass_b}
                    P(f"  {rule} {name:15s} {g}: masked {st.mean(mr.values()):.1%} vs random {st.mean(mrr.values()):.1%} "
                      f"(diff {100 * d:+.1f} pp [{100 * lo:+.1f}, {100 * hi:+.1f}]); harmful LOO {st.mean(hr.values()):.1%}; "
                      f"masked helpful {st.mean(mh.values()):.1%}; enrichment {er:.2f} [{elo:.2f}, {ehi:.2f}] vs random {err_:.2f} "
                      f"(diff lo {dlo:+.2f}); masked by size " + " ".join(f"{k}:{binm[k] / bins[k]:.0%}" for k in ("1", "2", "3-4", "5+") if bins[k]))
        P("\nGATE 1 (R3; pass needs (a) and (b) in >= 3 of 4 collections, A4 Verified dev only):")
        js["gate1"] = {}
        for g, d in gate1.items():
            k = sum(v["pass_a"] and v["pass_b"] for v in d.values()); need = 1 if g == "A4" else 3
            js["gate1"][g] = {"collections": d, "passes": k, "pass": k >= need}
            P(f"  {g}: passes in {k} collection(s) -> {'PASS' if k >= need else 'FAIL'}  "
              + "  ".join(f"{n}: a={v['pass_a']} b={v['pass_b']}" for n, v in d.items()))

    # ---------------- A2
    if "a2" in SECT:
        P("\n# A2: training-free group scoring (accuracy; beneficial / harmful mass vs the same rule's linear version)")
        ref_rule = max(("R1", "R2", "R3", "R4", "R5", "R6", "R7"), key=lambda r: st.mean(p1[n]["exp1"]["mean"][r] for n in C))
        ref = {n: p1[n]["exp1"]["mean"][ref_rule] for n in C}
        P(f"  Gate 3 reference: fixed rule {ref_rule}, equal-weight mean {st.mean(ref.values()):.3f}")
        variants = [(None, "linear", r) for r in SCORE_RULES] + [(g, f, r) for g in ("A1", "A2", "A3") for f in ("cap", "log", "sqrt") for r in SCORE_RULES]
        a2 = {}
        for g, f, r in variants:
            accs = {}; ben = {}; har = {}
            for n in C:
                pt, pb, ph = [], [], []
                for T in data[n]:
                    xs, bs_, hs = [], [], []
                    for S in T["subs"]:
                        lab = {c: T["lab"][c] for c in S}; us = seps(T, S)
                        a = select(rule_E(r, EG(us, S, g, f), T["J"], S), lab, S)
                        a0 = select(rule_E(r, U.E_of(us, S), T["J"], S), lab, S)
                        xs.append(a); bs_.append(max(a - a0, 0)); hs.append(max(a0 - a, 0))
                    pt.append(st.mean(xs)); pb.append(st.mean(bs_)); ph.append(st.mean(hs))
                accs[n] = st.mean(pt); ben[n] = st.mean(pb); har[n] = st.mean(ph)
            m = st.mean(accs.values()); gain = 100 * (m - st.mean(ref.values())); worst = min(100 * (accs[n] - ref[n]) for n in C)
            ok = gain >= 3 and worst >= -2
            key = f"{g or 'none'}|{f}|{r}"; a2[key] = {"acc": accs, "ben": ben, "har": har, "mean": m, "gain_pp": gain, "worst_pp": worst, "gate3": ok}
            P(f"  {key:16s} " + "  ".join(f"{n[:9]} {accs[n]:.3f}" for n in C) + f"  | mean {m:.3f} ({gain:+.1f} pp vs ref; worst {worst:+.1f})"
              + f"  ben/har " + " ".join(f"{ben[n]:.3f}/{har[n]:.3f}" for n in C) + ("  GATE3 PASS" if ok else ""))
        js["a2"] = {"ref_rule": ref_rule, "ref": ref, "variants": a2}

    # ---------------- A3
    if "a3" in SECT:
        P("\n# A3: group-level oracles under R3 (labels; diagnostic)")
        a3 = {}
        for n in C:
            rows = []
            for T in data[n]:
                xs = []
                for S in T["subs"]:
                    lab = {c: T["lab"][c] for c in S}; J = {c: T["J"][c] for c in S}; us = seps(T, S)
                    r3 = select(rule_E("R3", U.E_of(us, S), J, S), lab, S)
                    if not us:
                        xs.append((r3, r3, r3, r3, select(J, lab, S), 0, 0, 0)); continue
                    g2x = best_over(reach_counts(us, S), S, J, lab, "R3")
                    vec = lambda G: tuple(sum(c in us[i][2] for i in G) for c in S)
                    gA1 = groups_of(us, S, "A1"); gA2 = groups_of(us, S, "A2")
                    rA1 = reach_groups([vec(G) for G in gA1]); rA2 = reach_groups([vec(G) for G in gA2])
                    g2g = best_over(rA1, S, J, lab, "R3"); g2go = best_over(rA2, S, J, lab, "R3")
                    g4g = max(select(J, lab, S), g2g, best_over(rA1, S, J, lab, "R1"))
                    xs.append((r3, g2x, g2g, g2go, g4g, len(us), len(gA1), len(gA2)))
                rows.append([st.mean(x[i] for x in xs) for i in range(8)])
            m = [st.mean(r[i] for r in rows) for i in range(8)]
            rec = (m[2] - m[0]) / (m[1] - m[0]) if m[1] > m[0] else float("nan")
            a3[n] = {"R3": m[0], "G2x": m[1], "G2g_A1": m[2], "G2g_A2": m[3], "G4g": m[4], "units": m[5], "groups_A1": m[6], "groups_A2": m[7], "recovered": rec}
            P(f"  {n:15s} R3 {m[0]:.3f}  G2x {m[1]:.3f}  G2g(A1) {m[2]:.3f}  G2g(A2) {m[3]:.3f}  G4g {m[4]:.3f}  "
              f"share of G2x-R3 recovered by G2g(A1) {rec:.0%}; decision units per pool: units {m[5]:.1f}, A1 groups {m[6]:.1f}, A2 groups {m[7]:.1f}")
        js["a3"] = a3

    # ---------------- A4
    if "a4" in SECT:
        P("\n# A4: Pro recomposition (same tasks): headroom by k")
        states = {}
        for T in data["Pro"]:
            lab0 = T["lab"]; C_ = [c for c in T["pool"] if lab0[c]]; W_ = [c for c in T["pool"] if not lab0[c]]
            if len(C_) < 3 or len(W_) < 3:
                continue
            rng = random.Random(f"comp-{T['t']}"); rng.shuffle(C_); rng.shuffle(W_); states[T["t"]] = {}
            for k in (1, 2, 3):
                pools = []
                for i in range(4 if QUICK else 20):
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
                                us.append((v, p, frozenset(c for c in vv if not vv[c]), frozenset(c for c in vv if vv[c]), o, None, None))
                    r = {rl: select(U.rule_scores(rl, U.E_of(us, S), J, S, us), lab, S) for rl in U.RULES}
                    G1s = [u for u in us if not any(lab[c] for c in u[2])]
                    r["G1s"] = select(U.rule_scores("R3", U.E_of(G1s, S), J, S), lab, S)
                    rc = reach_counts(us, S) if us else {tuple(0 for _ in S)}
                    r["G2x"] = best_over(rc, S, J, lab, "R3"); r["E1x"] = best_over(rc, S, J, lab, "R1")
                    r["G3"] = max(r["R1"], r["R2"], r["R3"]); r["G4x"] = max(r["R2"], r["G2x"], r["E1x"])
                    pools.append(r)
                states[T["t"]][k] = pools
        ts = list(states); a4 = {}; HFE = {}
        for k in (1, 2, 3):
            mean_rule = {rl: st.mean(st.mean(p[rl] for p in states[t][k]) for t in ts) for rl in U.RULES}
            bstar = max(mean_rule, key=mean_rule.get)
            per = {t: {key: st.mean(p[key] for p in states[t][k]) for key in list(U.RULES) + ["G1s", "G2x", "G3", "G4x"]} for t in ts}
            HE = [per[t]["G2x"] - per[t]["R3"] for t in ts]; HF = [per[t]["G3"] - per[t][bstar] for t in ts]; HJ = [per[t]["G4x"] - per[t][bstar] for t in ts]
            HFE[k] = {t: per[t]["G3"] - per[t][bstar] - (per[t]["G2x"] - per[t]["R3"]) for t in ts}
            impE = {(t, i) for t in ts for i, p in enumerate(states[t][k]) if p["G2x"] - p[bstar] > EPS}
            impF = {(t, i) for t in ts for i, p in enumerate(states[t][k]) if p["G3"] - p[bstar] > EPS}
            jac = len(impE & impF) / len(impE | impF) if impE | impF else float("nan")
            a4[k] = {"B*": bstar, "B*acc": mean_rule[bstar], "R3": st.mean(per[t]["R3"] for t in ts), "H_E": 100 * st.mean(HE), "H_F": 100 * st.mean(HF),
                     "H_J": 100 * st.mean(HJ), "G2x_minus_G1s": 100 * st.mean(per[t]["G2x"] - per[t]["G1s"] for t in ts), "jaccard_G2x_G3": jac}
            P(f"  k={k} (n={len(ts)}): B*={bstar} {mean_rule[bstar]:.3f}; R3 {a4[k]['R3']:.3f}; H_E {a4[k]['H_E']:+.1f}  H_F {a4[k]['H_F']:+.1f}  "
              f"H_J {a4[k]['H_J']:+.1f} pp; G2x-G1s {a4[k]['G2x_minus_G1s']:+.1f} pp; Jaccard(G2x, G3 improved pools) {jac:.2f}")
        d31, lo31, hi31 = boot([HFE[3][t] - HFE[1][t] for t in ts], "a4-31")
        mono = st.mean(HFE[1].values()) < st.mean(HFE[2].values()) < st.mean(HFE[3].values())
        jdec = a4[1]["jaccard_G2x_G3"] > a4[2]["jaccard_G2x_G3"] > a4[3]["jaccard_G2x_G3"]
        shift = mono and lo31 > 0 and jdec
        P(f"  (H_F - H_E) k=3 minus k=1: {100 * d31:+.1f} pp [{100 * lo31:+.1f}, {100 * hi31:+.1f}]; monotone {mono}; Jaccard decreasing {jdec} "
          f"-> composition shifts the bottleneck: {shift}")
        js["a4"] = {"by_k": a4, "HFE_31": [d31, lo31, hi31], "monotone": mono, "jaccard_decreasing": jdec, "shift": shift}

    # ---------------- A5
    if "a5" in SECT:
        P("\n# A5: simple adaptive fusion (accuracy)")
        pools = {n: [] for n in C}
        for n in C:
            for T in data[n]:
                w = 1 / len(T["subs"])
                for S in T["subs"]:
                    lab = {c: T["lab"][c] for c in S}; J = T["J"]; us = seps(T, S); E = U.E_of(us, S)
                    a = {rl: select(U.rule_scores(rl, E, J, S, us), lab, S) for rl in ("R1", "R2", "R3", "R4", "R5")}
                    jt = U.top_set({c: J[c] for c in S}); gs = groups_of(us, S, "A1") if us else []
                    nrej = sum(any(c in us[G[0]][2] for c in jt) for G in gs)
                    a["F4"] = a["R4"] if nrej >= 2 else a["R5"]
                    fx = feats(T, S, us); a["F5"] = a["R4"] if fx[5] == 1.0 else a["R3"]
                    pools[n].append((T["t"], w, fx, a))
        for n in C:
            tr = [p for m in C if m != n for p in pools[m] if abs(p[3]["R4"] - p[3]["R5"]) > EPS]
            Xm = np.array([p[2] for p in tr]); y = np.array([float(p[3]["R4"] > p[3]["R5"]) for p in tr]); w = np.array([p[1] for p in tr])
            pr = fit_lr(Xm, y, w)(np.array([p[2] for p in pools[n]]))
            for p, q in zip(pools[n], pr):
                p[3]["F6"] = p[3]["R4"] if q >= 0.5 else p[3]["R5"]
        a5 = {}
        for n in C:
            bt = defaultdict(lambda: defaultdict(list))
            for t, w, fx, a in pools[n]:
                for key, v in a.items():
                    bt[key][t].append(v)
            a5[n] = {key: st.mean(st.mean(v) for v in d.values()) for key, d in bt.items()}
            a5[n]["F7"] = p1[n]["exp1"]["mean"]["G3"]
        for key in ("R1", "R2", "R3", "R4", "F4", "F5", "F6", "F7"):
            m = st.mean(a5[n][key] for n in C); gain = 100 * (m - st.mean(ref.values())); worst = min(100 * (a5[n][key] - ref[n]) for n in C)
            P(f"  {key:3s} " + "  ".join(f"{n[:9]} {a5[n][key]:.3f}" for n in C) + f"  | mean {m:.3f} ({gain:+.1f} pp vs {ref_rule}; worst {worst:+.1f})"
              + ("  GATE3 PASS" if key in ("F4", "F5", "F6") and gain >= 3 and worst >= -2 else ""))
        js["a5"] = a5
    sfx = ("_quick" if QUICK else "") + ("" if len(SECT) == 5 else "_" + "".join(SECT))
    (R / f"phase2a{sfx}.txt").write_text("\n".join(rep) + "\n")
    (R / f"phase2a{sfx}.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
