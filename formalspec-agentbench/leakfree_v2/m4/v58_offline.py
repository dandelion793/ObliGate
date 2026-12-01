"""v5.8 offline analyses (obligate_experiments/PLAN_v58_offline.md). Zero LLM calls.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/v58_offline.py
"""
from __future__ import annotations

import json
import random
import statistics as st
from collections import defaultdict
from itertools import combinations

import numpy as np

import utility_phase1 as U
import phase2a as PA
import crossmethod as CM
from dev_adjudication_eval import fuse
from v2_eval import N_SUBSETS, select
from v3_eval import X, rows_by_task, score, verdicts

R = U.R; O = X / "obligate_experiments"


def boot(xs, seed, n=10000):
    a = np.array(xs, float); rng = np.random.default_rng(abs(hash(seed)) % 2**32)
    b = a[rng.integers(0, len(a), (n, len(a)))].mean(1)
    return float(a.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def hx(rej, lab, cands):
    nc = sum(lab[c] for c in cands); nw = len(cands) - nc
    fw = sum(1 for c in rej if not lab[c]) / max(nw, 1); fc = sum(1 for c in rej if lab[c]) / max(nc, 1)
    return float(fw > fc), float(fc > fw)


def part_expect(o, acc, lab):
    cands = sorted(o); cls = defaultdict(list)
    for c in cands:
        cls[o[c]].append(c)
    keys = list(cls); a = len({o[c] for c in cands if acc[c]})
    pt = [hx([c for k in keys if k not in s for c in cls[k]], lab, cands) for s in combinations(keys, a)]
    return float(np.mean([y[0] for y in pt])), float(np.mean([y[1] for y in pt]))


# ------------------------------------------------------------------ O1
def O1(P, js):
    tasks = json.load(open(O / "samples/req_ablation25.json"))
    run = O / "req_ablation/run"
    chk = {"P1": X / "m4_decisive/test_oracle.jsonl", "P2": O / "req_ablation/oracle_P2.jsonl", "P3": O / "req_ablation/oracle_P3.jsonl"}
    jud = {"P1": X / "m4_decisive/test_judge.jsonl", "P2": O / "req_ablation/judge_P2.jsonl", "P3": O / "req_ablation/judge_P3.jsonl"}
    Q = {a: rows_by_task(f, False) for a, f in chk.items()}
    JD = {b: {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(f))} for b, f in jud.items()}
    per = defaultdict(dict); ver_stats = {a: defaultdict(lambda: np.zeros(6)) for a in chk}
    for t in tasks:
        pd = run / "tasks" / t / "probes"
        Es = {}
        for a in chk:
            varying, rows, base, ver = verdicts(pd, Q[a].get(t, {}), 0)
            pool = sorted(c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8)
            lab = {c: rows[c]["label"] for c in pool}
            Es[a] = score(pool, rows, varying, ver, lab)[0]
            for p in varying:
                if p not in ver:
                    continue
                o = {c: rows[c]["obs"][p]["out"] for c in pool if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                acc = {c: x in ver[p][0] for c, x in o.items()}
                if len(set(acc.values())) < 2:
                    continue
                cands = sorted(o); rej = [c for c in cands if not acc[c]]
                h, x = hx(rej, lab, cands); eh, ex = part_expect(o, acc, lab)
                nc = sum(lab[c] for c in cands)
                ver_stats[a][t] += np.array([h, x, eh, ex, sum(lab[c] for c in rej), nc])
        C = [c for c in pool if lab[c]]; W = [c for c in pool if not lab[c]]
        rng = random.Random(f"{t}-v2"); subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
        for a in chk:
            for b in jud:
                J = {c: JD[b].get((t, c)) if JD[b].get((t, c)) is not None else 0.5 for c in pool}
                accs = []; eacc = []; jacc = []
                for S in subs:
                    l = {c: lab[c] for c in S}; e = {c: Es[a][c] for c in S}; j = {c: J[c] for c in S}
                    accs.append(select(fuse(e, j), l, S)); eacc.append(select(e, l, S)); jacc.append(select(j, l, S))
                per[t][(a, b)] = (st.mean(accs), st.mean(eacc), st.mean(jacc))
    ts = list(per); res = {}
    for a in chk:
        for b in jud:
            res[f"{a}|{b}"] = {"F": st.mean(per[t][(a, b)][0] for t in ts), "E": st.mean(per[t][(a, b)][1] for t in ts),
                               "J": st.mean(per[t][(a, b)][2] for t in ts)}
    eff = {}
    for a in ("P2", "P3"):
        eff[f"checker {a}-P1"] = boot([per[t][(a, "P1")][0] - per[t][("P1", "P1")][0] for t in ts], f"c{a}")
        eff[f"checker {a}-P1 (E alone)"] = boot([per[t][(a, "P1")][1] - per[t][("P1", "P1")][1] for t in ts], f"ce{a}")
        eff[f"review {a}-P1"] = boot([per[t][("P1", a)][0] - per[t][("P1", "P1")][0] for t in ts], f"r{a}")
        eff[f"review {a}-P1 (J alone)"] = boot([per[t][("P1", a)][2] - per[t][("P1", "P1")][2] for t in ts], f"rj{a}")
    eff["checker P3-P2"] = boot([per[t][("P3", "P1")][0] - per[t][("P2", "P1")][0] for t in ts], "c32")
    eff["review P3-P2"] = boot([per[t][("P1", "P3")][0] - per[t][("P1", "P2")][0] for t in ts], "r32")
    vs = {}
    for a, d in ver_stats.items():
        M = np.array([d[t] for t in ts if t in d]); s = M.sum(0)
        vs[a] = {"separating": float(s[0] + s[1]), "helpful": s[0] / (s[0] + s[1]) if s[0] + s[1] else None,
                 "excess_part": (s[0] / (s[0] + s[1]) - s[2] / (s[2] + s[3])) if s[0] + s[1] else None,
                 "false_rej_share": s[4] / s[5] if s[5] else None}
    js["O1"] = {"tasks": len(ts), "acc": res, "effects": eff, "verdicts": vs}
    P(f"O1 (Pro {len(ts)} tasks): F(E_a,J_b): " + "  ".join(f"{k} {v['F']:.3f}" for k, v in res.items()))
    for k, v in eff.items():
        P(f"   {k:28s} {100 * v[0]:+.1f} pp [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]")
    for a, v in vs.items():
        P(f"   checker {a}: separating verdicts {v['separating']:.0f}, helpful {v['helpful']:.3f}, excess over partition chance {100 * v['excess_part']:+.1f} pp, "
          f"false-rejection share {v['false_rej_share']:.3f}")


# ------------------------------------------------------------------ O2
def unit_effect(rejS, S, J, lab, base):
    E0 = dict(base); a0 = select(U.rule_scores("R3", E0, J, S), lab, S)
    E = dict(base)
    for c in rejS:
        E[c] -= 1
    return select(U.rule_scores("R3", E, J, S), lab, S) - a0


def O2(P, js):
    out = {}
    og = {name: PA.load(name, b, t, g, d, j) for name, role, b, t, g, d, j in U.COLL}
    tg = CM.load_all()
    for src, data in (("OG", og), ("TG", tg)):
        for name, D in data.items():
            per = defaultdict(lambda: np.zeros(3)); cnt = defaultdict(float)
            for T in D:
                w = 1 / len(T["subs"])
                for S in T["subs"]:
                    lab = {c: T["lab"][c] for c in S}; J = T["J"]
                    if src == "OG":
                        us = [u for u in T["units"] if U.sep_in(u, S)]; base = {c: 0 for c in S}
                    else:
                        us = [u for u in T["tg"]["units"] if CM.sep(u, S)]; base = CM.base_of(T["tg"], S, len(T["tg"]["units"]))
                    for u in us:
                        rej = u[2] & set(S); obs = unit_effect(rej, S, J, lab, base)
                        if src == "OG":
                            o = {c: u[4].get(c) for c in S if u[4].get(c) is not None}
                            acc_set = {c for c in o if c not in u[2]}
                        else:
                            ok = [c for c in S if T["tg"]["status"].get(c) == "OK"]
                            o = {c: ("A" if c in u[3] else "R") for c in ok}; acc_set = {c for c in ok if c in u[3]}
                        cands = sorted(o)
                        if len(cands) < 2:
                            continue
                        nrej = len([c for c in cands if c not in acc_set])
                        rs = [unit_effect(set(s), S, J, lab, base) for s in combinations(cands, nrej)]
                        cls = defaultdict(list)
                        for c in cands:
                            cls[o[c]].append(c)
                        keys = list(cls); na = len({o[c] for c in acc_set})
                        rp = [unit_effect({c for k in keys if k not in s for c in cls[k]}, S, J, lab, base) for s in combinations(keys, na)]
                        per[T["t"]] += w * np.array([obs, np.mean(rs), np.mean(rp)]); cnt[T["t"]] += w
            ts = [t for t in per if cnt[t] > 0]
            x = [per[t] / cnt[t] for t in ts]
            obs = boot([v[0] for v in x], f"o2o{src}{name}"); es = boot([v[0] - v[1] for v in x], f"o2s{src}{name}"); ep = boot([v[0] - v[2] for v in x], f"o2p{src}{name}")
            out[f"{src}|{name}"] = {"tasks": len(ts), "observed": obs, "excess_size": es, "excess_part": ep}
            P(f"O2 {src} {name:15s} tasks {len(ts)}: mean unit effect {100 * obs[0]:+.2f} pp; excess over size-chance {100 * es[0]:+.2f} "
              f"[{100 * es[1]:+.2f}, {100 * es[2]:+.2f}]; over partition-chance {100 * ep[0]:+.2f} [{100 * ep[1]:+.2f}, {100 * ep[2]:+.2f}]")
    js["O2"] = out


# ------------------------------------------------------------------ O3
def O3(P, js):
    res = {}
    for name, role, b, t, g, d, j in U.COLL:
        if name == "DeepSWE":
            continue
        D = U.load_collection(b, t, g, d, j)
        st_ = {T["t"]: U.be_items(name, T) for T in D}
        for k in (1, 2, 3):
            BR, HR, BL, HL = [], [], [], []
            for tt, v in st_.items():
                if k not in v or not v[k]:
                    continue
                br, hr, bl, hl = [], [], [], []
                for S, lab, J, E in v[k]:
                    a0 = select(fuse(E, J), lab, S); dl = {}
                    for c in S:
                        E2 = dict(E); E2[c] -= 1; dl[c] = select(fuse(E2, J), lab, S) - a0
                    Wc = [c for c in S if not lab[c]]; Cc = [c for c in S if lab[c]]
                    br.append(st.mean(dl[c] for c in Wc)); hr.append(-st.mean(dl[c] for c in Cc))
                    F = fuse(E, J); m = max(F.values()); top = [c for c in S if F[c] == m]
                    bl.append(st.mean(dl[l] if not lab[l] else st.mean(dl[c] for c in Wc) for l in top))
                    hl.append(-st.mean(dl[l] if lab[l] else st.mean(dl[c] for c in Cc) for l in top))
                BR.append(st.mean(br)); HR.append(st.mean(hr)); BL.append(st.mean(bl)); HL.append(st.mean(hl))
            q = lambda B, H: (st.mean(H) / (st.mean(B) + st.mean(H))) if st.mean(B) + st.mean(H) > 0 else None
            res[f"{name}|{k}"] = {"n": len(BR), "q_random": q(BR, HR), "q_leader": q(BL, HL), "chance": (4 - k) / 4,
                                   "B_random": st.mean(BR), "H_random": st.mean(HR)}
            r = res[f"{name}|{k}"]
            P(f"O3 {name:15s} k={k} (n={r['n']}): single-step q* random {r['q_random']:.2f}, leader {r['q_leader']:.2f}; chance {(4 - k) / 4:.2f}; "
              f"B {100 * r['B_random']:.1f} pp, H {100 * r['H_random']:.1f} pp")
    js["O3"] = res


# ------------------------------------------------------------------ O4
def O4(P, js):
    p1 = json.load(open(R / "utility_phase1.json")); out = {}
    from rq1_main import COLL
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
                    acc = {c: x in ver[p][0] for c, x in o.items()}
                    if len(set(acc.values())) < 2:
                        continue
                    h, x = hx([c for c in o if not acc[c]], lab, sorted(o)); eh, ex_ = part_expect(o, acc, lab)
                    s += np.array([h, x, eh, ex_])
            if s[0] + s[1] > 0 and s[2] + s[3] > 0:
                ex[t] = s[0] / (s[0] + s[1]) - s[2] / (s[2] + s[3])
        pt = p1[name]["exp1"]["per_task"]; ts = [t for t in ex if t in pt]
        def spear(a, b):
            ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b)); return float(np.corrcoef(ra, rb)[0, 1])
        y1 = [pt[t]["R3"] - pt[t]["R2"] for t in ts]; y2 = [pt[t]["R1"] - pt[t]["Random"] for t in ts]; x = [ex[t] for t in ts]
        rng = np.random.default_rng(0); r1 = spear(x, y1); r2 = spear(x, y2); b1, b2 = [], []
        for _ in range(2000):
            idx = rng.integers(0, len(ts), len(ts))
            xa = [x[i] for i in idx]
            if len(set(xa)) > 1:
                b1.append(spear(xa, [y1[i] for i in idx])); b2.append(spear(xa, [y2[i] for i in idx]))
        out[name] = {"tasks": len(ts), "rho_fusion_minus_J": [r1, float(np.nanpercentile(b1, 2.5)), float(np.nanpercentile(b1, 97.5))],
                     "rho_E_minus_random": [r2, float(np.nanpercentile(b2, 2.5)), float(np.nanpercentile(b2, 97.5))]}
        P(f"O4 {name:15s} tasks {len(ts)}: Spearman(excess helpful, F-J) {r1:+.2f} [{out[name]['rho_fusion_minus_J'][1]:+.2f}, {out[name]['rho_fusion_minus_J'][2]:+.2f}]; "
          f"(excess helpful, E-Random) {r2:+.2f} [{out[name]['rho_E_minus_random'][1]:+.2f}, {out[name]['rho_E_minus_random'][2]:+.2f}]")
    js["O4"] = out


def main():
    rep, js = [], {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    for f in (O1, O3, O4, O2):
        f(P, js)
        (R / "v58_offline.txt").write_text("\n".join(rep) + "\n"); (R / "v58_offline.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
