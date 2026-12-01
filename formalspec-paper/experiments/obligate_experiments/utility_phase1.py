"""Phase 1 (Route B feasibility), offline, zero LLM cost. See obligate_experiments/PLAN_utility_phase1.md.
Exp1 oracle upper bounds, Exp2 ranking-rule replay (accuracy, utility decomposition, break-even), Exp3 real-evidence replay.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/utility_phase1.py [--quick] -> results/utility_phase1.{txt,json}
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from dev_adjudication_eval import fuse, ranks  # noqa: E402
from v2_eval import N_SUBSETS, select  # noqa: E402
from v3_eval import X, rows_by_task, score, verdicts  # noqa: E402
from rq1_main import COLL  # noqa: E402

R = X / "obligate_experiments/results"
QUICK = "--quick" in sys.argv
QS = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
RULES = ("R1", "R2", "R3", "R4", "R5", "R6", "R7")
RQ1_ARMS = ("Random", "J", "E_generic", "F(E_generic,J)", "E_union", "F(E_union,J)")


# ---------------------------------------------------------------- data
def load_collection(balanced, tasks, gen, diff, judge):
    """-> list of task dicts: pool, lab, J, units (set, probe, rej frozenset, acc frozenset), subsets."""
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    q = {"generic": rows_by_task(gen[1], False), "diff": rows_by_task(diff[1], False)}
    runs = {"generic": gen[0], "diff": diff[0]}
    out = []
    for t in tasks:
        parts, rows0, ok = {}, None, True
        for v in ("generic", "diff"):
            pd = runs[v] / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
                ok = False; break
            parts[v] = verdicts(pd, q[v].get(t, {}), 0)
            rows0 = rows0 or parts[v][1]
        if not ok:
            continue
        rows_g = parts["generic"][1]
        pool = sorted(c for c in rows_g if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8) if balanced else sorted(rows_g)
        lab = {c: rows0[c]["label"] for c in pool}
        C = [c for c in pool if lab[c]]; W = [c for c in pool if not lab[c]]
        if not C or not W:
            continue
        units, Echeck = [], {}
        for v in ("generic", "diff"):
            varying, rows, base, ver = parts[v]
            Echeck[v] = score(pool, rows, varying, ver, lab)[0]
            for p in varying:
                if p not in ver:
                    continue
                o = {c: rows[c]["obs"][p]["out"] for c in pool if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                vv = {c: x in ver[p][0] for c, x in o.items()}
                if len(set(vv.values())) < 2:
                    continue
                units.append((v, p, frozenset(c for c in vv if not vv[c]), frozenset(c for c in vv if vv[c])))
        Eu = {c: -sum(c in u[2] for u in units) for c in pool}
        assert all(Eu[c] == Echeck["generic"][c] + Echeck["diff"][c] for c in pool), t
        J = {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in pool}
        if balanced:
            rng = random.Random(f"{t}-v2")
            subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
        else:
            subs = [pool]
        out.append({"t": t, "pool": pool, "lab": lab, "J": J, "units": units, "subs": subs, "rows": rows0, "parts": parts})
    return out


def E_of(units, S):
    E = {c: 0 for c in S}
    for u in units:
        for c in u[2]:
            if c in E:
                E[c] -= 1
    return E


def sep_in(u, S):
    r = u[2] & set(S)
    return 0 < len(r) < len(S)


# ---------------------------------------------------------------- rules
def rule_scores(rule, E, J, S, units=None):
    if rule == "R1":
        return dict(E)
    if rule == "R2":
        return {c: J[c] for c in S}
    if rule == "R3":
        return fuse(E, {c: J[c] for c in S})
    n = len(S)
    rE = ranks(E); rJ = ranks({c: J[c] for c in S})
    if rule == "R4":
        return {c: rE[c] + rJ[c] / (n + 1) for c in S}
    if rule == "R5":
        return {c: rJ[c] + rE[c] / (n + 1) for c in S}
    if rule == "R6":
        def mm(d):
            lo, hi = min(d.values()), max(d.values())
            return {c: 0.0 if hi == lo else (d[c] - lo) / (hi - lo) for c in d}
        a, b = mm(E), mm({c: J[c] for c in S})
        return {c: 0.5 * a[c] + 0.5 * b[c] for c in S}
    if rule == "R7":
        sc = {c: 0 for c in S}
        for i, c in enumerate(S):
            for d in S[i + 1:]:
                vc = sum(d in u[2] and c in u[3] for u in units); vd = sum(c in u[2] and d in u[3] for u in units)
                if vc > vd:
                    sc[c] += 1; sc[d] -= 1
                elif vd > vc:
                    sc[d] += 1; sc[c] -= 1
        return {c: sc[c] + rJ[c] / (n + 1) for c in S}
    raise ValueError(rule)


def acc_rule(rule, units, J, lab, S):
    return select(rule_scores(rule, E_of(units, S), J, S, units), lab, S)


def top_set(sc):
    m = max(sc.values()); return {c for c in sc if sc[c] == m}


# ---------------------------------------------------------------- Exp1
def g2(units, J, lab, S, seed, n_orders):
    res = []
    for i in range(n_orders):
        rng = random.Random(f"g2-{seed}-{i}"); us = [u for u in units if sep_in(u, S)]; rng.shuffle(us)
        kept = []; a = acc_rule("R3", kept, J, lab, S)
        for u in us:
            a2 = acc_rule("R3", kept + [u], J, lab, S)
            if a2 > a + 1e-12:
                kept.append(u); a = a2
        res.append((a, kept))
    return res


def exp1_pool(T, S):
    lab = {c: T["lab"][c] for c in S}; J = T["J"]; U = T["units"]
    Ug = [u for u in U if u[0] == "generic"]
    r = {"Random": st.mean(lab.values())}
    for rule in RULES:
        r[rule] = acc_rule(rule, U, J, lab, S)
    r["E_generic"] = acc_rule("R1", Ug, J, lab, S); r["F(E_generic,J)"] = acc_rule("R3", Ug, J, lab, S)
    for rule in ("R4", "R5", "R6", "R7"):
        r[f"{rule}_generic"] = acc_rule(rule, Ug, J, lab, S)
    G1 = [u for u in U if not (u[2] & set(S)) or any(not lab[c] for c in u[2] & set(S))]
    G1s = [u for u in U if not any(lab[c] for c in u[2] & set(S))]
    r["G0"] = r["R3"]
    r["G1"] = acc_rule("R3", G1, J, lab, S); r["G1s"] = acc_rule("R3", G1s, J, lab, S)
    g = g2(U, J, lab, S, f"{T['t']}-{'|'.join(S)}", 3 if QUICK else 10)
    r["G2"] = st.mean(a for a, _ in g); r["G2max"] = max(a for a, _ in g)
    r["G3"] = max(r["R1"], r["R2"], r["R3"])
    cands = [r["R2"], r["R1"], r["R3"], acc_rule("R1", G1, J, lab, S), r["G1"], acc_rule("R1", G1s, J, lab, S), r["G1s"],
             r["G2max"]] + [acc_rule("R1", k, J, lab, S) for _, k in g]
    r["G4"] = max(cands); r["G4_lt1"] = float(r["G4"] < 1 - 1e-12)
    return r


# ---------------------------------------------------------------- Exp2(b): decomposition of diff over generic
def decomp_pool(T, S, rule):
    lab = {c: T["lab"][c] for c in S}; J = T["J"]
    Ug = [u for u in T["units"] if u[0] == "generic"]; Ud = [u for u in T["units"] if u[0] == "diff"]
    sc0 = rule_scores(rule, E_of(Ug, S), J, S, Ug); a0 = select(sc0, lab, S); top0 = top_set(sc0)
    lead_ok = st.mean(lab[c] for c in top0)
    rec = []
    for u in Ud:
        if not sep_in(u, S):
            continue
        rj = u[2] & set(S); nc = sum(lab[c] for c in rj); nw = len(rj) - nc
        ty = "correct" if nw and not nc else ("false" if nc and not nw else "mixed")
        sc = rule_scores(rule, E_of(Ug + [u], S), J, S, Ug + [u])
        rec.append((ty, top_set(sc) != top0, select(sc, lab, S) - a0, lead_ok))
    return rec


# ---------------------------------------------------------------- Exp2(c): break-even per rule
def curve(items, rule, target, nsim, seed):
    rng = random.Random(seed); out = []
    for q in QS:
        tot = 0.0; n = 0
        for S, lab, J, E0 in items:
            a0 = select(rule_scores(rule, E0, J, S), lab, S); C = [c for c in S if lab[c]]; W = [c for c in S if not lab[c]]
            for _ in range(nsim):
                E = dict(E0)
                for _ in range(2):
                    pool = W if rng.random() < q else C
                    if target == "leader":
                        top = rng.choice(sorted(top_set(rule_scores(rule, E, J, S))))
                        E[top if top in pool else rng.choice(pool)] -= 1
                    else:
                        E[rng.choice(pool)] -= 1
                tot += select(rule_scores(rule, E, J, S), lab, S) - a0; n += 1
        out.append(tot / n)
    return out


def breakeven(c):
    if c[0] >= 0:
        return "<0.3"
    for i in range(1, len(QS)):
        if c[i - 1] < 0 <= c[i]:
            return round(QS[i - 1] + (QS[i] - QS[i - 1]) * (-c[i - 1]) / (c[i] - c[i - 1]), 3)
    return ">0.9"


def be_items(name, T):
    """decision states as comp_reliability_x2: Verified natural pools; Pro recomposition 20 pools per k (E per pool)."""
    lab0 = T["lab"]; J = T["J"]; parts = [T["parts"]["generic"], T["parts"]["diff"]]
    Epool = lambda S: {c: sum(score(S, rows, v, ver, {c2: lab0[c2] for c2 in S})[0][c] for v, rows, b, ver in parts) for c in S}
    if name != "Pro":
        S = T["pool"]
        if len(S) != 4:
            return {}
        k = sum(lab0[c] for c in S)
        return {k: [(S, {c: lab0[c] for c in S}, J, Epool(S))]} if k in (1, 2, 3) else {}
    C = [c for c in T["pool"] if lab0[c]]; W = [c for c in T["pool"] if not lab0[c]]
    if len(C) < 3 or len(W) < 3:
        return {}
    rng = random.Random(f"comp-{T['t']}"); rng.shuffle(C); rng.shuffle(W); out = {}
    for k in (1, 2, 3):
        its = []
        for i in range(20):
            S = sorted({C[(i * k + j) % len(C)] for j in range(k)} | {W[(i * (4 - k) + j) % len(W)] for j in range(4 - k)})
            if len(S) == 4:
                its.append((S, {c: lab0[c] for c in S}, J, Epool(S)))
        out[k] = its
    return out


# ---------------------------------------------------------------- Exp3: replay
def replay_pool(T, S, order, seed):
    lab = {c: T["lab"][c] for c in S}; J = T["J"]; rng = random.Random(seed)
    rem = [u for u in T["units"] if sep_in(u, S)]; rng.shuffle(rem)
    kept = []; a = acc_rule("R3", kept, J, lab, S); steps = []
    while rem:
        if order == "random":
            u = rem[0]
        elif order == "leader":
            top = top_set(rule_scores("R3", E_of(kept, S), J, S))
            hit = [x for x in rem if x[2] & top]
            u = hit[0] if hit else rem[0]
        elif order == "disagree":
            u = min(rem, key=lambda x: abs(len(x[2] & set(S)) - len(S) / 2))
        elif order == "minority":
            u = min(rem, key=lambda x: len(x[2] & set(S)))
        elif order == "oracle":
            u = max(rem, key=lambda x: acc_rule("R3", kept + [x], J, lab, S))
        rem.remove(u)
        a2 = acc_rule("R3", kept + [u], J, lab, S); kept.append(u)
        steps.append((a2 - a, u)); a = a2
    return steps


def curve_frac(base, steps, grid=11):
    accs = [base]
    for d, _ in steps:
        accs.append(accs[-1] + d)
    n = len(steps)
    return [accs[round(i * n / (grid - 1))] for i in range(grid)] if n else [base] * grid


# ---------------------------------------------------------------- main
def boot_diff(xs, seed="b"):
    rng = random.Random(seed); bs = sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(2000))
    return st.mean(xs), bs[50], bs[1949]


def main():
    rep, js = [], {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    data = {}
    for name, role, balanced, tasks, gen, diff, judge in COLL:
        data[name] = load_collection(balanced, tasks, gen, diff, judge)
        if QUICK:
            data[name] = data[name][:6]
            for T in data[name]:
                T["subs"] = T["subs"][:10]
    rq1 = json.load(open(R / "rq1_main.json"))
    P("# Exp1: oracle upper bounds (expected accuracy; per-task means; Pro/DeepSWE over 120 1+3 subsets)\n")
    keys1 = ["Random"] + list(RULES) + ["E_generic", "F(E_generic,J)", "R4_generic", "R5_generic", "R6_generic", "R7_generic",
                                        "G0", "G1", "G1s", "G2", "G2max", "G3", "G4", "G4_lt1"]
    gate = {}
    for name, D in data.items():
        per = {}
        for T in D:
            rs = [exp1_pool(T, S) for S in T["subs"]]
            per[T["t"]] = {k: st.mean(r[k] for r in rs) for k in keys1}
        m = {k: st.mean(p[k] for p in per.values()) for k in keys1}
        if not QUICK:
            ref = rq1[name]["mean"] if "mean" in rq1.get(name, {}) else None
            if ref:
                chk = {"J": "R2", "E_union": "R1", "F(E_union,J)": "R3", "E_generic": "E_generic", "F(E_generic,J)": "F(E_generic,J)"}
                bad = {a: (ref[a], m[b]) for a, b in chk.items() if abs(ref[a] - m[b]) > 1e-9}
                P(f"  RQ1 reproduction check {name}: {'OK' if not bad else bad}")
        nonor = [k for k in keys1 if k not in ("Random", "G0", "G1", "G1s", "G2", "G2max", "G3", "G4", "G4_lt1")]
        bstar = max(nonor, key=lambda k: m[k])
        d = [per[t]["G2"] - per[t][bstar] for t in per]
        mb, lo, hi = boot_diff(d, f"g2-{name}")
        gate[name] = {"B*": bstar, "B*acc": m[bstar], "D_pp": 100 * mb, "ci": [100 * lo, 100 * hi]}
        P(f"== {name} (n={len(per)})")
        P("  " + "  ".join(f"{k}={m[k]:.3f}" for k in keys1))
        P(f"  B* = {bstar} {m[bstar]:.3f}; G2 - B* = {100 * mb:+.1f} pp [{100 * lo:+.1f}, {100 * hi:+.1f}]; "
          f"G1-G0 {100 * (m['G1'] - m['G0']):+.1f}, G1s-G0 {100 * (m['G1s'] - m['G0']):+.1f}, G2-G0 {100 * (m['G2'] - m['G0']):+.1f}, "
          f"G3-G0 {100 * (m['G3'] - m['G0']):+.1f}, G4-B* {100 * (m['G4'] - m[bstar]):+.1f} pp")
        js.setdefault(name, {})["exp1"] = {"mean": m, "per_task": per}
    Dm = st.mean(g["D_pp"] for g in gate.values())
    band = "no-go (<3pp)" if Dm < 3 else ("limited (3-8pp)" if Dm < 8 else ("go (8-15pp)" if Dm < 15 else "go, priority (>=15pp)"))
    P(f"\nGATE: mean D over collections = {Dm:+.1f} pp -> {band}")
    js["gate"] = {"per_collection": gate, "mean_D_pp": Dm, "band": band}

    P("\n# Exp2(b): diff-targeted units added alone to generic evidence, per rule")
    for name, D in data.items():
        for rule in RULES:
            agg = {ty: {"n": 0.0, "flip": 0.0, "eff": 0.0, "lead_ok_flip": [], } for ty in ("correct", "false", "mixed")}
            for T in D:
                w = 1 / len(T["subs"])
                for S in T["subs"]:
                    for ty, ch, de, lo_ in decomp_pool(T, S, rule):
                        a = agg[ty]; a["n"] += w; a["eff"] += w * de
                        if ch:
                            a["flip"] += w; a["lead_ok_flip"].append((w, lo_))
            row = []
            for ty, a in agg.items():
                lw = sum(x for x, _ in a["lead_ok_flip"])
                lok = sum(x * y for x, y in a["lead_ok_flip"]) / lw if lw else float("nan")
                a["mean_eff"] = a["eff"] / a["n"] if a["n"] else 0.0; a["flip_eff"] = a["eff"] / a["flip"] if a["flip"] else 0.0
                a["leader_correct_among_flips"] = lok; del a["lead_ok_flip"]
                row.append(f"{ty} n={a['n']:.1f} flips={a['flip']:.1f} eff/flip={a['flip_eff']:+.3f} leaderOK|flip={lok:.2f}")
            P(f"  {name:15s} {rule}: " + " | ".join(row))
            js[name].setdefault("exp2b", {})[rule] = agg

    P("\n# Exp2(c): break-even q* per rule (random / leader placement)")
    nsim = {"Pro": 6 if QUICK else 30, "other": 20 if QUICK else 200}
    for name in ("Pro", "Verified dev", "Verified fresh"):
        states = {T["t"]: be_items(name, T) for T in data[name]}
        for rule in ("R1", "R3", "R4", "R5", "R6"):
            cells = []
            for k in (1, 2, 3):
                for tg in ("random", "leader"):
                    curves = [curve(v[k], rule, tg, nsim["Pro" if name == "Pro" else "other"], f"{t}-{k}-{tg}" if name == "Pro" else f"{t}-{tg}")
                              for t, v in states.items() if k in v and v[k]]
                    if not curves:
                        cells.append((k, tg, None)); continue
                    mean = [st.mean(c[i] for c in curves) for i in range(len(QS))]
                    cells.append((k, tg, breakeven(mean)))
            P(f"  {name:15s} {rule}: " + "  ".join(f"k={k} {tg[:4]} {b}" for k, tg, b in cells))
            js[name].setdefault("exp2c", {})[rule] = cells

    P("\n# Exp3: real-evidence replay under R3 from the J-only state")
    for name, D in data.items():
        res = {}
        for order, seeds in (("random", 3 if QUICK else 10), ("leader", 3), ("disagree", 1), ("minority", 1), ("oracle", 1)):
            ben = har = red = nst = 0.0; curves = []; sib = [0, 0]; finals = []
            for T in D:
                w = 1 / len(T["subs"]); tc = []
                for S in T["subs"]:
                    lab = {c: T["lab"][c] for c in S}; base = acc_rule("R3", [], T["J"], lab, S)
                    for sd in range(seeds):
                        steps = replay_pool(T, S, order, f"{T['t']}-{'|'.join(S)}-{order}-{sd}")
                        ww = w / seeds
                        for dlt, u in steps:
                            nst += ww; ben += ww * max(dlt, 0); har += ww * max(-dlt, 0); red += ww * (abs(dlt) < 1e-12)
                            if order == "random" and dlt < -1e-12:
                                sib[1] += 1
                                sib[0] += any(x is not u and (x[2] & set(S)) == (u[2] & set(S)) for x in T["units"] if sep_in(x, S))
                        tc.append(curve_frac(base, steps))
                curves.append([st.mean(c[i] for c in tc) for i in range(11)])
            cm = [st.mean(c[i] for c in curves) for i in range(11)]
            res[order] = {"units_per_task": nst / len(D), "benefit_mass": ben / len(D), "harm_mass": har / len(D),
                          "redundant_share": red / nst if nst else 0, "curve": cm,
                          "harmful_with_identical_sibling": (sib[0] / sib[1]) if sib[1] else None}
            P(f"  {name:15s} {order:8s} units/task {nst / len(D):5.1f}  benefit {ben / len(D):.3f}  harm {har / len(D):.3f}  "
              f"redundant {res[order]['redundant_share']:.0%}  curve " + " ".join(f"{x:.3f}" for x in cm[::2])
              + (f"  harmful-with-sibling {res[order]['harmful_with_identical_sibling']:.0%}" if res[order]["harmful_with_identical_sibling"] is not None else ""))
        js[name]["exp3"] = res

    suffix = "_quick" if QUICK else ""
    (R / f"utility_phase1{suffix}.txt").write_text("\n".join(rep) + "\n")
    (R / f"utility_phase1{suffix}.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
