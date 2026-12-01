"""Cross-method replication (A) and composition-induced ranking reversal (B); PLAN_crossmethod.md. Offline.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/crossmethod.py [--quick]
"""
from __future__ import annotations

import ast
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
from phase2a import fit_lr  # noqa: F401  (not used; keeps module set aligned)

R = U.R; X = U.X; EPS = 1e-12
QUICK = "--quick" in sys.argv
TG_DIR = {"Pro": X / "m6_testgrad_pro/test", "Verified dev": X / "m6_testgrad_pro/verified",
          "Verified fresh": X / "v3_frozen/pooled68/testgrad"}
NATIVE = {"Pro": 0.268, "Verified dev": 0.581, "Verified fresh": 0.595}


def lit(x):
    return ast.literal_eval(x) if isinstance(x, str) else x


def load_tg(name, t):
    d = TG_DIR[name] / t
    if not (d / "result.json").exists():
        return None
    r = json.loads((d / "result.json").read_text())
    steps = [json.loads(l) for l in open(d / "steps.jsonl")]
    last = steps[-1]; nodes = lit(last["nodes"]); status = lit(last["status"])
    ver = {n: v for n, v in (r.get("verdicts") or {}).items() if v in ("PASS", "FAIL")}
    units = []
    for n, v in ver.items():
        acc, rej = set(), set()
        for c, stt in status.items():
            if stt != "OK":
                continue
            passed = (nodes.get(c) or {}).get(n) == "PASS"
            (acc if (v == "PASS" and passed) or (v == "FAIL" and not passed) else rej).add(c)
        units.append(("tg", n, frozenset(rej), frozenset(acc)))
    return {"units": units, "status": status, "scores": r.get("scores") or {}, "steps": int(r.get("steps", len(steps))),
            "loss": int(r.get("loss", 1)), "n_ver": len(ver)}


# ---------------------------------------------------------------- scoring with a fixed base penalty (non-OK last)
def base_of(tg, S, n_units):
    on = tg is not None and tg["loss"] == 0  # native: unscored (None, last) only when a differential suite exists
    return {c: (-(n_units + 1) if on and tg["status"].get(c, "MISSING") != "OK" else 0) for c in S}


def E_of(units, S, base):
    E = dict(base)
    for u in units:
        for c in u[2]:
            if c in E:
                E[c] -= 1
    return E


def acc(rule, units, S, J, lab, base):
    return select(U.rule_scores(rule, E_of(units, S, base), J, S, units), lab, S)


def sep(u, S):
    r = u[2] & set(S); a = u[3] & set(S)
    return bool(r) and bool(a)


def reach(units, S, base):
    types = Counter(frozenset(u[2] & set(S)) for u in units if sep(u, S))
    rs = {tuple(base[c] for c in S)}
    for ty, m in types.items():
        ind = tuple(1 if c in ty else 0 for c in S)
        rs = {tuple(x - j * i for x, i in zip(e, ind)) for e in rs for j in range(m + 1)}
    return rs


def best(rs, S, J, lab, rule):
    return max(select(U.rule_scores(rule, dict(zip(S, e)), J, S), lab, S) for e in rs)


def boot(xs, seed, n=2000):
    rng = random.Random(seed); bs = sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(n))
    return st.mean(xs), bs[int(0.025 * n)], bs[int(0.975 * n) - 1]


# ---------------------------------------------------------------- data
def load_all():
    data = {}
    for name, role, balanced, tasks, gen, diff, judge in U.COLL:
        if name not in TG_DIR:
            continue
        D = U.load_collection(balanced, tasks, gen, diff, judge); out = []
        for T in D:
            tg = load_tg(name, T["t"])
            if tg is None:
                continue
            T["tg"] = tg
            if QUICK:
                T["subs"] = T["subs"][:10]
            out.append(T)
        data[name] = out[:8] if QUICK else out
    return data


def sanity(data, P):
    for name, D in data.items():
        bad = 0
        for T in D:
            tg = T["tg"]; n = len(tg["units"])
            for c, s in tg["scores"].items():
                if s is None or tg["status"].get(c) != "OK":
                    continue
                if n - sum(c in u[2] for u in tg["units"]) != s:
                    bad += 1
        accs = []
        for T in D:
            xs = []
            for S in T["subs"]:
                lab = {c: T["lab"][c] for c in S}
                b = base_of(T["tg"], S, len(T["tg"]["units"]))
                xs.append(acc("R1", T["tg"]["units"], S, T["J"], lab, b))
            accs.append(st.mean(xs))
        P(f"  sanity {name}: score mismatches {bad}; native-equivalent R1 accuracy {st.mean(accs):.3f} (stored {NATIVE[name]:.3f}); n={len(D)}")


# ---------------------------------------------------------------- A
def side(T, src):
    if src == "TG":
        return T["tg"]["units"], lambda S: base_of(T["tg"], S, len(T["tg"]["units"]))
    return T["units"], lambda S: {c: 0 for c in S}


def A1_A4(data, P, js):
    for name, D in data.items():
        for src in ("OG", "TG"):
            per = {}
            for T in D:
                us, bf = side(T, src); rows = []
                for S in T["subs"]:
                    lab = {c: T["lab"][c] for c in S}; J = T["J"]; b = bf(S)
                    r = {rl: acc(rl, us, S, J, lab, b) for rl in U.RULES}
                    r["J"] = select({c: J[c] for c in S}, lab, S)
                    r["has_sep"] = float(any(sep(u, S) for u in us))
                    G1s = [u for u in us if not any(lab[c] for c in u[2] & set(S))]
                    r["G1s"] = acc("R3", G1s, S, J, lab, b)
                    rs = reach(us, S, b)
                    r["G2x"] = best(rs, S, J, lab, "R3"); r["E1x"] = best(rs, S, J, lab, "R1")
                    r["G3"] = max(r["R1"], r["R2"], r["R3"]); r["G4x"] = max(r["R2"], r["G2x"], r["E1x"])
                    # A2 decomposition from J-only state
                    dec = []
                    for rule in ("R3", "R4", "R6"):
                        sc0 = U.rule_scores(rule, dict(b), J, S, []); a0 = select(sc0, lab, S); top0 = U.top_set(sc0)
                        lok = st.mean(lab[c] for c in top0)
                        for u in us:
                            if not sep(u, S):
                                continue
                            rj = u[2] & set(S); nc = sum(lab[c] for c in rj); nw = len(rj) - nc
                            ty = "correct" if nw and not nc else ("false" if nc and not nw else "mixed")
                            sc = U.rule_scores(rule, E_of([u], S, b), J, S, [u])
                            dec.append((rule, ty, U.top_set(sc) != top0, select(sc, lab, S) - a0, lok))
                    r["dec"] = dec
                    rows.append(r)
                w = 1 / len(rows)
                per[T["t"]] = {"rows": rows, "w": w}
            keys = list(U.RULES) + ["J", "has_sep", "G1s", "G2x", "E1x", "G3", "G4x"]
            m = {k: st.mean(st.mean(r[k] for r in v["rows"]) for v in per.values()) for k in keys}
            ts = list(per)
            dl = {rl: boot([st.mean(r[rl] for r in per[t]["rows"]) - st.mean(r["J"] for r in per[t]["rows"]) for t in ts], f"a1-{name}-{src}-{rl}")
                  for rl in ("R1", "R3", "R4", "R6")}
            bstar = max(U.RULES, key=lambda k: m[k])
            recov = (m[bstar] - m["R3"]) / (m["G4x"] - m["R3"]) if m["G4x"] > m["R3"] + EPS else float("nan")
            agg = defaultdict(lambda: {"n": 0.0, "flip": 0.0, "eff": 0.0, "lok": [], })
            for t in ts:
                w = per[t]["w"]
                for r in per[t]["rows"]:
                    for rule, ty, ch, de, lo in r["dec"]:
                        a = agg[(rule, ty)]; a["n"] += w; a["eff"] += w * de
                        if ch:
                            a["flip"] += w; a["lok"].append((w, lo))
            dec = {}
            for (rule, ty), a in agg.items():
                lw = sum(x for x, _ in a["lok"]); lok = sum(x * y for x, y in a["lok"]) / lw if lw else float("nan")
                dec[f"{rule}|{ty}"] = {"n": a["n"], "flips": a["flip"], "flip_eff": a["eff"] / a["flip"] if a["flip"] else 0.0,
                                       "p_leader_correct": lok, "nochange_share": 1 - a["flip"] / a["n"] if a["n"] else float("nan")}
            js.setdefault("A", {}).setdefault(name, {})[src] = {"mean": m, "delta_vs_J": dl, "B*": bstar, "recoverability": recov,
                                                                 "decomp": dec, "n": len(ts)}
            P(f"== {name} {src} (n={len(ts)}): pools with separating unit {m['has_sep']:.0%}; J {m['J']:.3f}  "
              + "  ".join(f"{rl} {m[rl]:.3f}" for rl in U.RULES))
            P("   delta vs J: " + "  ".join(f"{rl} {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]" for rl, v in dl.items()))
            P(f"   oracles: G1s {m['G1s']:.3f} G2x {m['G2x']:.3f} E-only exact {m['E1x']:.3f} G3 {m['G3']:.3f} G4x {m['G4x']:.3f}; "
              f"B*={bstar} {m[bstar]:.3f}; G2x-B* {100 * (m['G2x'] - m[bstar]):+.1f} pp; recoverability {recov:.0%}")
            for rule in ("R3", "R4", "R6"):
                P(f"   decomp {rule}: " + " | ".join(
                    f"{ty} n={dec[f'{rule}|{ty}']['n']:.1f} flips={dec[f'{rule}|{ty}']['flips']:.1f} eff/flip={dec[f'{rule}|{ty}']['flip_eff']:+.2f} "
                    f"P(leaderOK|flip)={dec[f'{rule}|{ty}']['p_leader_correct']:.2f} nochange={dec[f'{rule}|{ty}']['nochange_share']:.0%}"
                    for ty in ("correct", "false", "mixed") if f"{rule}|{ty}" in dec))


def be_items_tg(name, T, src):
    lab0 = T["lab"]; J = T["J"]
    def units_in(S):
        if src == "TG":
            us = [u for u in T["tg"]["units"] if sep(u, S)]; b = base_of(T["tg"], S, len(T["tg"]["units"]))
        else:
            us = []; b = {c: 0 for c in S}
            for v in ("generic", "diff"):
                varying, rws, base, ver = T["parts"][v]
                for p in varying:
                    if p not in ver:
                        continue
                    o = {c: rws[c]["obs"][p]["out"] for c in S if rws[c]["status"] == "OK" and p in rws[c].get("obs", {})}
                    vv = {c: x in ver[p][0] for c, x in o.items()}
                    if len(set(vv.values())) >= 2:
                        us.append((v, p, frozenset(c for c in vv if not vv[c]), frozenset(c for c in vv if vv[c])))
        return us, b
    if name != "Pro":
        S = T["pool"]
        if len(S) != 4:
            return {}
        k = sum(lab0[c] for c in S)
        if k not in (1, 2, 3):
            return {}
        us, b = units_in(S)
        return {k: [(S, {c: lab0[c] for c in S}, J, E_of(us, S, b), us, b)]}
    C_ = [c for c in T["pool"] if lab0[c]]; W_ = [c for c in T["pool"] if not lab0[c]]
    if len(C_) < 3 or len(W_) < 3:
        return {}
    rng = random.Random(f"comp-{T['t']}"); rng.shuffle(C_); rng.shuffle(W_); out = {}
    for k in (1, 2, 3):
        its = []
        for i in range(4 if QUICK else 20):
            S = sorted({C_[(i * k + j) % len(C_)] for j in range(k)} | {W_[(i * (4 - k) + j) % len(W_)] for j in range(4 - k)})
            if len(S) == 4:
                us, b = units_in(S)
                its.append((S, {c: lab0[c] for c in S}, J, E_of(us, S, b), us, b))
        out[k] = its
    return out


def A3(data, P, js):
    nsim = {"Pro": 6 if QUICK else 30, "other": 20 if QUICK else 200}
    for name, D in data.items():
        states = {T["t"]: be_items_tg(name, T, "TG") for T in D}
        for rule in ("R1", "R3", "R4"):
            cells = []
            for k in (1, 2, 3):
                for tg in ("random", "leader"):
                    cs = [U.curve([x[:4] for x in v[k]], rule, tg, nsim["Pro" if name == "Pro" else "other"],
                                  f"{t}-{k}-{tg}" if name == "Pro" else f"{t}-{tg}") for t, v in states.items() if k in v and v[k]]
                    nk = len(cs)
                    cells.append((k, tg, U.breakeven([st.mean(c[i] for c in cs) for i in range(len(U.QS))]) if cs else None, nk))
            js.setdefault("A3", {}).setdefault(name, {})[rule] = cells
            P(f"  A3 {name:15s} TG {rule}: " + "  ".join(f"k={k} {tg[:4]} {b} (n={nk})" for k, tg, b, nk in cells))


def A5(data, P, js):
    for name, D in data.items():
        # (a) iterations
        curve = []
        for t_ in range(1, 9):
            xs = []
            for T in D:
                tg = T["tg"]; reached = tg["loss"] == 0 and tg["steps"] <= t_
                ys = []
                for S in T["subs"]:
                    lab = {c: T["lab"][c] for c in S}
                    if reached:
                        ys.append(acc("R1", tg["units"], S, T["J"], lab, base_of(tg, S, len(tg["units"]))))
                    else:
                        ys.append(st.mean(lab.values()))
                xs.append(st.mean(ys))
            cov = st.mean(float(T["tg"]["loss"] == 0 and T["tg"]["steps"] <= t_) for T in D)
            curve.append((t_, cov, st.mean(xs)))
        # (b) replay from J-only (R3)
        ben = har = red = nst = 0.0; cv = []
        for T in D:
            tc = []
            for S in T["subs"]:
                lab = {c: T["lab"][c] for c in S}; b = base_of(T["tg"], S, len(T["tg"]["units"]))
                us0 = [u for u in T["tg"]["units"] if sep(u, S)]
                for sd in range(3 if QUICK else 10):
                    rng = random.Random(f"{T['t']}-{'|'.join(S)}-tg-{sd}"); us = list(us0); rng.shuffle(us)
                    a = acc("R3", [], S, T["J"], lab, b); accs = [a]; kept = []
                    w = 1 / (len(T["subs"]) * (3 if QUICK else 10))
                    for u in us:
                        kept.append(u); a2 = acc("R3", kept, S, T["J"], lab, b); dl = a2 - a
                        nst += w; ben += w * max(dl, 0); har += w * max(-dl, 0); red += w * (abs(dl) < EPS); a = a2; accs.append(a)
                    n = len(us); tc.append([accs[round(i * n / 5)] for i in range(6)] if n else [accs[0]] * 6)
            cv.append([st.mean(c[i] for c in tc) for i in range(6)])
        cm = [st.mean(c[i] for c in cv) for i in range(6)]
        js.setdefault("A5", {})[name] = {"iterations": curve, "replay_curve": cm, "redundant": red / nst if nst else None,
                                         "benefit": ben / len(D), "harm": har / len(D)}
        P(f"  A5 {name:15s} iterations (step, coverage, native acc): " + " ".join(f"{t_}:{c:.0%}/{a:.3f}" for t_, c, a in curve))
        P(f"     replay R3 from J-only: " + " ".join(f"{x:.3f}" for x in cm) + f"; redundant {red / nst if nst else float('nan'):.0%}; "
          f"benefit/harm {ben / len(D):.3f}/{har / len(D):.3f}")


# ---------------------------------------------------------------- B
def B(data, P, js):
    D = data["Pro"]; per = {}
    for T in D:
        st_og = be_items_tg("Pro", T, "OG"); st_tg = be_items_tg("Pro", T, "TG")
        if not st_og or not st_tg:
            continue
        per[T["t"]] = {}
        for k in (1, 2, 3):
            vals = defaultdict(list)
            for (S, lab, J, Eo, uo, bo), (_, _, _, Et, ut, bt) in zip(st_og[k], st_tg[k]):
                for rl in U.RULES:
                    vals[f"OG-{rl}"].append(select(U.rule_scores(rl, Eo, J, S, uo), lab, S))
                ug = [u for u in uo if u[0] == "generic"]; Eg = E_of(ug, S, bo)
                vals["OG-Egen"].append(select(Eg, lab, S)); vals["OG-F(Egen,J)"].append(select(U.rule_scores("R3", Eg, J, S), lab, S))
                for rl in ("R1", "R3", "R4", "R6"):
                    vals[f"TG-{rl}"].append(select(U.rule_scores(rl, Et, J, S, ut), lab, S))
            per[T["t"]][k] = {s: st.mean(v) for s, v in vals.items()}
    ts = list(per); sel = list(per[ts[0]][1])
    A = {k: {s: st.mean(per[t][k][s] for t in ts) for s in sel} for k in (1, 2, 3)}
    P(f"  B tasks {len(ts)}; selectors {len(sel)}")
    for k in (1, 2, 3):
        P(f"  k={k}: " + "  ".join(f"{s} {A[k][s]:.3f}" for s in sorted(sel, key=lambda s: -A[k][s])))

    def tau_b(x, y):
        n = len(x); c = d = tx = ty = 0
        for i in range(n):
            for j in range(i + 1, n):
                a = np.sign(x[i] - x[j]); b = np.sign(y[i] - y[j])
                if a == 0 and b == 0:
                    continue
                if a == 0:
                    tx += 1
                elif b == 0:
                    ty += 1
                elif a == b:
                    c += 1
                else:
                    d += 1
        return (c - d) / math.sqrt((c + d + tx) * (c + d + ty)) if (c + d + tx) and (c + d + ty) else float("nan")
    taus = {f"{a}-{b}": tau_b([A[a][s] for s in sel], [A[b][s] for s in sel]) for a, b in ((1, 2), (2, 3), (1, 3))}
    P("  Kendall tau-b: " + "  ".join(f"k{p} {v:.2f}" for p, v in taus.items()))
    M = {k: np.array([[per[t][k][s] for s in sel] for t in ts]) for k in (1, 2, 3)}
    rng = np.random.default_rng(0); idx = rng.integers(0, len(ts), size=(10000 if not QUICK else 500, len(ts)))
    B1 = M[1][idx].mean(1); B3 = M[3][idx].mean(1)  # (nb, nsel)
    pairs = []
    for i in range(len(sel)):
        for j in range(i + 1, len(sel)):
            d1 = A[1][sel[i]] - A[1][sel[j]]; d3 = A[3][sel[i]] - A[3][sel[j]]
            b1 = B1[:, i] - B1[:, j]; b3 = B3[:, i] - B3[:, j]; bi = b1 - b3
            ci1 = np.percentile(b1, [2.5, 97.5]); ci3 = np.percentile(b3, [2.5, 97.5]); cii = np.percentile(bi, [2.5, 97.5])
            num = np.sign(d1) != np.sign(d3) and d1 != 0 and d3 != 0
            mean_ = num and abs(d1) >= 0.03 and abs(d3) >= 0.03
            rob = mean_ and (ci1[0] > 0 or ci1[1] < 0) and (ci3[0] > 0 or ci3[1] < 0)
            pairs.append({"A": sel[i], "B": sel[j], "d1": d1, "d3": d3, "ci1": ci1.tolist(), "ci3": ci3.tolist(), "I": d1 - d3,
                          "ciI": cii.tolist(), "numerical": bool(num), "meaningful": bool(mean_), "robust": bool(rob)})
    n_num = sum(p["numerical"] for p in pairs); n_mean = sum(p["meaningful"] for p in pairs); n_rob = sum(p["robust"] for p in pairs)
    n_int = sum(p["ciI"][0] > 0 or p["ciI"][1] < 0 for p in pairs)
    P(f"  pairs {len(pairs)}: numerical reversals {n_num}, meaningful {n_mean}, robust {n_rob}; interaction CI excludes 0: {n_int}")
    for p in sorted(pairs, key=lambda p: -abs(p["I"]))[:8]:
        P(f"    {p['A']} vs {p['B']}: d(k=1) {100 * p['d1']:+.1f} [{100 * p['ci1'][0]:+.1f}, {100 * p['ci1'][1]:+.1f}]  d(k=3) {100 * p['d3']:+.1f} "
          f"[{100 * p['ci3'][0]:+.1f}, {100 * p['ci3'][1]:+.1f}]  I {100 * p['I']:+.1f} [{100 * p['ciI'][0]:+.1f}, {100 * p['ciI'][1]:+.1f}]"
          + ("  ROBUST" if p["robust"] else ("  meaningful" if p["meaningful"] else ("  numerical" if p["numerical"] else ""))))
    # regret
    reg = {}
    for k in (1, 2, 3):
        sk = max(sel, key=lambda s: A[k][s])
        for k2 in (1, 2, 3):
            reg[f"{k}->{k2}"] = {"best_at_k": sk, "regret": max(A[k2].values()) - A[k2][sk]}
    cvr = {}
    order = list(ts); random.Random("cv-0").shuffle(order); folds = [order[i::5] for i in range(5)]
    for k in (1, 2, 3):
        for k2 in (1, 2, 3):
            if k == k2:
                continue
            per_task = []
            for f in folds:
                tr = [t for t in ts if t not in f]
                sk = max(sel, key=lambda s: st.mean(per[t][k][s] for t in tr))
                sk2 = max(sel, key=lambda s: st.mean(per[t][k2][s] for t in tr))
                per_task += [per[t][k2][sk2] - per[t][k2][sk] for t in f]
            cvr[f"{k}->{k2}"] = list(boot(per_task, f"cvr-{k}-{k2}"))
    P("  regret (descriptive): " + "  ".join(f"{p} {100 * v['regret']:.1f}pp (best@k {v['best_at_k']})" for p, v in reg.items() if p[0] != p[-1]))
    P("  regret (5-fold CV): " + "  ".join(f"{p} {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]" for p, v in cvr.items()))
    core = n_rob >= 2 or any(v[0] >= 0.03 and v[1] > 0 for v in cvr.values())
    P(f"  DECISION B: composition-aware evaluation as core contribution: {core}")
    js["B"] = {"tasks": len(ts), "acc": A, "tau_b": taus, "pairs": pairs, "counts": {"numerical": n_num, "meaningful": n_mean, "robust": n_rob,
               "interaction": n_int}, "regret": reg, "regret_cv": cvr, "core": core}


def main():
    rep, js = [], {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    data = load_all()
    P("# sanity"); sanity(data, P)
    P("\n# A1/A2/A4: discrimination, decomposition, recoverability (matched tasks; OG = ObliGate, TG = TestGRAD)"); A1_A4(data, P, js)
    P("\n# A3: break-even q* with TestGRAD decision states"); A3(data, P, js)
    P("\n# A5: budget-utility"); A5(data, P, js)
    P("\n# B: composition-induced ranking reversal (Pro recomposition)"); B(data, P, js)
    sfx = "_quick" if QUICK else ""
    (R / f"crossmethod{sfx}.txt").write_text("\n".join(rep) + "\n")
    (R / f"crossmethod{sfx}.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
