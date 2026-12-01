"""Phase 1 addendum S (exploratory; PLAN_utility_phase1.md): exact oracles, headroom decomposition, task overlap,
evidence interactions. Offline, zero LLM cost. Usage (from leakfree_v2): VERIFIED=1 python3 m4/utility_phase1_supp.py
"""
from __future__ import annotations

import json
import random
import statistics as st
from collections import Counter

import utility_phase1 as U
from dev_adjudication_eval import fuse
from v2_eval import select

R = U.R


def exact(T, S):
    lab = {c: T["lab"][c] for c in S}; J = {c: T["J"][c] for c in S}; Sset = set(S)
    types = Counter(frozenset(u[2] & Sset) for u in T["units"] if U.sep_in(u, S))
    reach = {tuple(0 for _ in S)}
    for ty, m in types.items():
        ind = tuple(1 if c in ty else 0 for c in S); new = set()
        for e in reach:
            for j in range(m + 1):
                new.add(tuple(x - j * i for x, i in zip(e, ind)))
        reach = new
    g2x = g1e = 0.0
    for e in reach:
        E = dict(zip(S, e))
        g2x = max(g2x, select(fuse(E, J), lab, S)); g1e = max(g1e, select(E, lab, S))
    r2 = select(J, lab, S)
    return {"G2x": g2x, "G1xE": g1e, "G4x": max(r2, g2x, g1e), "n_reach": len(reach)}


def interactions(T, S):
    lab = {c: T["lab"][c] for c in S}; J = T["J"]; Sset = set(S)
    us = [u for u in T["units"] if U.sep_in(u, S)]
    acc = lambda k: U.acc_rule("R3", k, J, lab, S)
    a0 = acc([]); g = [acc([u]) - a0 for u in us]
    comp = red = npair = 0
    for i in range(len(us)):
        for j in range(i + 1, len(us)):
            npair += 1; gij = acc([us[i], us[j]]) - a0
            if g[i] <= 1e-12 and g[j] <= 1e-12 and gij > 1e-12:
                comp += 1
            if g[i] > 1e-12 and g[j] > 1e-12 and gij <= max(g[i], g[j]) + 1e-12:
                red += 1
    af = acc(us); harm = masked = 0; rec_loo = rec_grp = 0.0
    for i, u in enumerate(us):
        loo = acc(us[:i] + us[i + 1:]) - af
        grp = [x for x in us if (x[2] & Sset) != (u[2] & Sset)]
        lgo = acc(grp) - af
        if loo > 1e-12:
            harm += 1; rec_loo += loo; rec_grp += lgo
        elif lgo > 1e-12:
            masked += 1
    return {"pairs": npair, "complementary": comp, "redundant": red, "units": len(us), "harmful_loo": harm,
            "masked_by_sibling": masked, "rec_loo": rec_loo, "rec_grp": rec_grp}


def boot(xs, seed):
    rng = random.Random(seed); bs = sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(2000))
    return st.mean(xs), bs[50], bs[1949]


def main():
    p1 = json.load(open(R / "utility_phase1.json")); rep = []; js = {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    allD = {}
    for name, role, balanced, tasks, gen, diff, judge in U.COLL:
        D = U.load_collection(balanced, tasks, gen, diff, judge); per1 = p1[name]["exp1"]["per_task"]
        bstar = p1["gate"]["per_collection"][name]["B*"]; per = {}
        for T in D:
            xs = [exact(T, S) for S in T["subs"]]; it = [interactions(T, S) for S in T["subs"]]
            p = {k: st.mean(x[k] for x in xs) for k in ("G2x", "G1xE", "G4x")}
            p.update({k: st.mean(x[k] for x in it) for k in it[0]})
            p.update({k: per1[T["t"]][k] for k in ("R3", "G2", "G3", "G1s", bstar)}); p["B*"] = per1[T["t"]][bstar]
            p["k"] = sum(T["lab"].values()) if not balanced else 1
            per[T["t"]] = p
        allD[name] = per
        ts = list(per)
        P(f"== {name} (n={len(ts)}; B* = {bstar}, best observed non-oracle rule, post hoc)")
        P(f"  greedy G2 {st.mean(per[t]['G2'] for t in ts):.3f}  exact G2x {st.mean(per[t]['G2x'] for t in ts):.3f}  "
          f"E-only exact {st.mean(per[t]['G1xE'] for t in ts):.3f}  G4x {st.mean(per[t]['G4x'] for t in ts):.3f}")
        hd = {}
        for lab_, a, b in (("EvidenceSel G2x-R3", "G2x", "R3"), ("Competitive G2x-B*", "G2x", "B*"),
                           ("Fusion G3-B*", "G3", "B*"), ("Joint G4x-B*", "G4x", "B*")):
            m, lo, hi = boot([per[t][a] - per[t][b] for t in ts], f"{name}-{lab_}")
            share = st.mean(per[t][a] - per[t][b] > 1e-9 for t in ts)
            hd[lab_] = {"pp": 100 * m, "ci": [100 * lo, 100 * hi], "tasks_improved": share}
            P(f"  {lab_:20s} {100 * m:+5.1f} pp [{100 * lo:+.1f}, {100 * hi:+.1f}]  tasks improved {share:.0%}")
        if not balanced:
            for k in (1, 2, 3):
                tk = [t for t in ts if per[t]["k"] == k]
                if tk:
                    P(f"  k={k} (n={len(tk)}): G2x-B* {100 * st.mean(per[t]['G2x'] - per[t]['B*'] for t in tk):+.1f}  "
                      f"G3-B* {100 * st.mean(per[t]['G3'] - per[t]['B*'] for t in tk):+.1f}  "
                      f"G4x-B* {100 * st.mean(per[t]['G4x'] - per[t]['B*'] for t in tk):+.1f}")
        imp = {o: {t for t in ts if per[t][o] - per[t]["B*"] > 1e-9} for o in ("G1s", "G2x", "G3")}
        jac = lambda a, b: len(a & b) / len(a | b) if a | b else float("nan")
        ov = {"G2x|G3": jac(imp["G2x"], imp["G3"]), "G1s|G2x": jac(imp["G1s"], imp["G2x"]), "G1s|G3": jac(imp["G1s"], imp["G3"]),
              "only_G2x": len(imp["G2x"] - imp["G3"]) / len(ts), "only_G3": len(imp["G3"] - imp["G2x"]) / len(ts),
              "both": len(imp["G2x"] & imp["G3"]) / len(ts), "neither": 1 - len(imp["G2x"] | imp["G3"]) / len(ts)}
        P("  overlap (tasks improved over B*): " + "  ".join(f"{k} {v:.2f}" for k, v in ov.items()))
        S_ = lambda k: sum(per[t][k] for t in ts)
        P(f"  interactions from J-only: complementary pairs {S_('complementary') / max(S_('pairs'), 1e-9):.1%}, redundant pairs "
          f"{S_('redundant') / max(S_('pairs'), 1e-9):.1%}; from full evidence: harmful (LOO) {S_('harmful_loo') / max(S_('units'), 1e-9):.1%} "
          f"of units, masked by an identical sibling {S_('masked_by_sibling') / max(S_('units'), 1e-9):.1%}; "
          f"mean recovery per harmful unit LOO {S_('rec_loo') / max(S_('harmful_loo'), 1e-9):+.3f} vs group-out {S_('rec_grp') / max(S_('harmful_loo'), 1e-9):+.3f}")
        js[name] = {"headroom": hd, "overlap": ov, "per_task": per}
    names = list(js)
    for key in ("Competitive G2x-B*", "Fusion G3-B*", "Joint G4x-B*", "EvidenceSel G2x-R3"):
        eq = st.mean(js[n]["headroom"][key]["pp"] for n in names)
        tw = sum(js[n]["headroom"][key]["pp"] * len(allD[n]) for n in names) / sum(len(allD[n]) for n in names)
        P(f"{key:20s} equal-weight mean {eq:+.1f} pp; task-weighted {tw:+.1f} pp")
        js.setdefault("means", {})[key] = {"equal": eq, "task_weighted": tw}
    (R / "utility_phase1_supp.txt").write_text("\n".join(rep) + "\n")
    (R / "utility_phase1_supp.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
