"""v6 Phase A (action oracle + null calibration) and Phase B (label-free predictability, leave-one-repo-out).
Pre-registered in obligate_experiments/PLAN_v6_phaseA.md. Offline only.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/v6_phaseA.py [--quick]
"""
from __future__ import annotations

import inspect
import json
import random
import statistics as st
import sys
from collections import defaultdict

import numpy as np

import utility_phase1 as U
import crossmethod as CM
from dev_adjudication_eval import fuse
from phase2a import fit_lr
from v2_eval import select

QUICK = "--quick" in sys.argv
R = U.R; X = U.X
DEV = ("Pro", "Verified dev"); SEC = ("Verified fresh", "DeepSWE")
GLM_JUDGE = X / "m8_glm_verified/judge.jsonl"
# cents per task, frozen in PLAN §3
COMP = {"Pro": dict(rev=2.69, req=0, gg=0.76, gc=1.21, dg=1.52, dc=0.39, tg=10.41),
        "Verified dev": dict(rev=0.35, req=1.60, gg=0.76, gc=0.07, dg=1.52, dc=0.08, tg=9.11, glm=0.40 + 6.44),
        "Verified fresh": dict(rev=0.38, req=1.61, gg=0.76, gc=0.10, dg=1.52, dc=0.17, tg=6.62),
        "DeepSWE": dict(rev=2.77, req=0, gg=0.76, gc=0.21, dg=1.52, dc=0.31)}


def costs(name):
    c = COMP[name]; a0 = c["rev"] + c["req"]; a1 = a0 + c["gg"] + c["gc"]; a2 = a1 + c["dg"] + c["dc"]
    out = {"a0": a0, "a1": a1, "a2": a2}
    if "tg" in c:
        out["a3"] = a0 + c["tg"]
    if "glm" in c:
        out["a4"] = c["glm"]; out["a5"] = c["glm"] + (a2 - a0) + c["req"]
    return out


def repo(t):
    return t[len("instance_"):].split("__")[0] if t.startswith("instance_") else t.split("__")[0]


def E_of(units, S, base=None):
    E = dict(base) if base else {c: 0 for c in S}
    for u in units:
        for c in u[2]:
            if c in E:
                E[c] -= 1
    return E


def sep(u, S):
    return bool(u[2] & set(S)) and bool(u[3] & set(S))


def top_set(sc):
    m = max(sc.values()); return frozenset(c for c in sc if sc[c] == m)


def margin(sc):
    v = sorted(sc.values(), reverse=True); return v[0] - v[1] if len(v) > 1 else 0.0


def ranks_avg(xs):
    a = np.array(xs, float); o = a.argsort(); r = np.empty(len(a)); r[o] = np.arange(len(a))
    for v in set(a.tolist()):
        m = a == v; r[m] = r[m].mean()
    return r


def spearman(x, y):
    if len(set(x)) < 2 or len(set(y)) < 2:
        return 0.0
    return float(np.corrcoef(ranks_avg(x), ranks_avg(y))[0, 1])


# ---------------------------------------------------------------- label-free features (no label argument by design)
def feats_s0(J, S):
    js = [J[c] for c in S]; m = max(js)
    return [m, margin({c: J[c] for c in S}), float(np.std(js)), sum(j == m for j in js), len(S)]


def feats_s1(T, J, S):
    varying, rows, base, ver = T["parts"]["generic"]
    n = len(base); ok_all = 0; var_s = 0; ncls = []
    for p in base:
        outs = []; exc = False
        for c in S:
            r = rows.get(c, {})
            if r.get("status") != "OK" or p not in r.get("obs", {}):
                exc = True; continue
            o = str(r["obs"][p]["out"]); outs.append(o); exc |= o.startswith("EXC")
        ok_all += not exc
        if len(set(outs)) > 1:
            var_s += 1; ncls.append(len(set(outs)))
    ug = [u for u in T["units"] if u[0] == "generic" and sep(u, S)]
    Eg = E_of(ug, S); Js = {c: J[c] for c in S}; F = fuse(Eg, Js); top = top_set(F)
    stab = (sum(top_set(fuse(E_of([v for v in ug if v is not u], S), Js)) == top for u in ug) / len(ug)) if ug else 1.0
    return [n, ok_all / n if n else 0.0, var_s / n if n else 0.0, len(ug), max(Eg.values()) - min(Eg.values()),
            spearman([Eg[c] for c in S], [J[c] for c in S]), margin(F), stab, st.mean(ncls) if ncls else 0.0]


for f in (feats_s0, feats_s1):
    assert not any(k in inspect.signature(f).parameters for k in ("lab", "labels", "k")), f


# ---------------------------------------------------------------- data
def load():
    glm = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(GLM_JUDGE))}
    data = {}
    for name, role, balanced, tasks, gen, diff, judge in U.COLL:
        D = U.load_collection(balanced, tasks[:6] if QUICK else tasks, gen, diff, judge); C = costs(name); out = []
        for T in D:
            t = T["t"]; tg = CM.load_tg(name, t) if name in CM.TG_DIR else None
            subs = T["subs"][:10] if QUICK else T["subs"]; inst = []
            for S in subs:
                lab = {c: T["lab"][c] for c in S}; J = T["J"]; Js = {c: J[c] for c in S}
                ug = [u for u in T["units"] if u[0] == "generic"]
                Eg = E_of(ug, S); Eu = E_of(T["units"], S)
                A = {"a0": select(Js, lab, S), "a1": select(fuse(Eg, Js), lab, S), "a2": select(fuse(Eu, Js), lab, S)}
                if tg is not None:
                    A["a3"] = CM.acc("R3", tg["units"], S, J, lab, CM.base_of(tg, S, len(tg["units"])))
                if name == "Verified dev":
                    Jg = {c: (glm.get((t, c)) if glm.get((t, c)) is not None else 0.5) for c in S}
                    A["a4"] = select(Jg, lab, S); A["a5"] = select(fuse(Eu, Jg), lab, S)
                inst.append({"A": A, "f0": feats_s0(J, S), "f1": feats_s1(T, J, S)})
            out.append({"t": t, "repo": repo(t), "inst": inst, "cost": C,
                        "nexec": len(T["parts"]["generic"][2]) + len(T["parts"]["diff"][2])})
        data[name] = out
    return data


def task_acc(T, a):
    return st.mean(i["A"][a] for i in T["inst"])


def boot(xs, seed, n=10000):
    a = np.array(xs, float); rng = np.random.default_rng(abs(hash(seed)) % 2**32 if not isinstance(seed, int) else seed)
    b = a[rng.integers(0, len(a), (n, len(a)))].mean(1)
    return [float(a.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5)), b]


# ---------------------------------------------------------------- Phase A
def phase_a(name, D, P, js):
    acts = sorted(set.intersection(*[set(T["inst"][0]["A"]) for T in D]))
    full = [a for a in sorted({a for T in D for a in T["inst"][0]["A"]})]
    Ts = [T for T in D if all(a in T["inst"][0]["A"] for a in full)]
    M = np.array([[task_acc(T, a) for a in full] for T in Ts])
    def gain(M_):
        return M_.max(1).mean() - M_.mean(0).max()
    G = gain(M); rng = np.random.default_rng(20261201)
    tm = M.mean(1, keepdims=True); am = M.mean(0, keepdims=True); gm = M.mean(); res = M - tm - (am - gm)
    nulls = []
    for _ in range(100 if QUICK else 1000):
        Rp = np.column_stack([res[rng.permutation(len(res)), j] for j in range(res.shape[1])])
        nulls.append(gain(np.clip(tm + (am - gm) + Rp, 0, 1)))
    nm, n95 = float(np.median(nulls)), float(np.percentile(nulls, 95))
    best = full[int(M.mean(0).argmax())]
    stop_ok = st.mean(i["A"]["a0"] >= i["A"]["a2"] for T in D for i in T["inst"])
    C = D[0]["cost"]
    ocost = st.mean(min(C[a] for a in full if T_i["A"][a] >= max(T_i["A"][b] for b in full)) for T in Ts for T_i in T["inst"])
    r = {"n": len(Ts), "actions": full, "mean": dict(zip(full, M.mean(0).round(4).tolist())), "best_fixed": best,
         "F": float(M.mean(0).max()), "O": float(M.max(1).mean()), "G": float(G), "null_median": nm, "null_95": n95,
         "excess": float(G - nm), "share_stop_lossless": stop_ok, "oracle_cost": ocost, "cost": C}
    js.setdefault("phaseA", {})[name] = r
    P(f"  {name} (n={len(Ts)}, actions {full}): means " + ", ".join(f"{a} {v:.3f}" for a, v in r["mean"].items()))
    P(f"    best fixed {best} {r['F']:.3f}; oracle {r['O']:.3f}; gain {100*G:.1f} pp; null median {100*nm:.1f}, 95th {100*n95:.1f}; "
      f"excess {100*(G-nm):.1f} pp; a0>=a2 on {100*stop_ok:.0f}% of instances; oracle cost {ocost:.2f} c vs a2 {C['a2']:.2f} c")
    return r


# ---------------------------------------------------------------- Phase B
GRID = [i * 5 for i in range(21)]


def pol_stop(T, th, key, idx, stop_a, go_a, extra=None):
    """per-instance decisions; returns (task acc, task cost, stop rate)."""
    acc, cost, stops = [], [], []
    for i in T["inst"]:
        s = i[key][idx] >= th and (extra is None or i[key][extra[0]] >= extra[1])
        a = stop_a if s else go_a; acc.append(i["A"][a]); cost.append(T["cost"][a]); stops.append(s)
    return st.mean(acc), st.mean(cost), st.mean(stops)


def fit_stop(train, key, idx, stop_a, go_a, extra=None):
    vals = [i[key][idx] for T in train for i in T["inst"]]
    ref = st.mean(task_acc(T, "a2") for T in train)
    for q in GRID:  # D1: smallest threshold (most stopping) with training loss <= 1 pp
        th = float(np.percentile(vals, q))
        if st.mean(pol_stop(T, th, key, idx, stop_a, go_a, extra)[0] for T in train) >= ref - 0.01:
            return th
    return float("inf")


def fit_lr_pol(train):
    models = {}
    for a in ("a1", "a2", "a3"):
        Xs, ys, ws = [], [], []
        for T in train:
            for i in T["inst"]:
                if a in i["A"]:
                    Xs.append(i["f0"]); ys.append(float(i["A"][a] > i["A"]["a0"])); ws.append(1 / len(T["inst"]))
        if len(set(ys)) == 2:
            models[a] = fit_lr(np.array(Xs), np.array(ys), np.array(ws))
    return models


def apply_lr(T, models):
    acc, cost = [], []
    for i in T["inst"]:
        best, bp = "a0", 0.5
        for a, m in models.items():
            if a in i["A"]:
                p = float(m(np.array([i["f0"]]))[0])
                if p > bp:
                    best, bp = a, p
        acc.append(i["A"][best]); cost.append(T["cost"][best])
    return st.mean(acc), st.mean(cost)


def best_fixed(train, T):
    cands = [a for a in ("a0", "a1", "a2", "a3") if a in T["inst"][0]["A"] and all(a in U_["inst"][0]["A"] for U_ in train)]
    a = max(cands, key=lambda a: st.mean(task_acc(U_, a) for U_ in train)); return task_acc(T, a), T["cost"][a]


def evaluate(train, test):
    th0 = fit_stop(train, "f0", 1, "a0", "a2")
    th1 = fit_stop(train, "f1", 6, "a1", "a2", extra=(7, 0.9))
    lr = fit_lr_pol(train); out = {}
    for T in test:
        a0, a2 = task_acc(T, "a0"), task_acc(T, "a2")
        s0 = pol_stop(T, th0, "f0", 1, "a0", "a2"); s1 = pol_stop(T, th1, "f1", 6, "a1", "a2", extra=(7, 0.9))
        out[T["t"]] = {"a0": a0, "a1": task_acc(T, "a1"), "a2": a2, "c_a2": T["cost"]["a2"], "c_a0": T["cost"]["a0"],
                       "c_a1": T["cost"]["a1"], "stop0": s0, "stop1": s1, "lr": apply_lr(T, lr), "fixed": best_fixed(train, T),
                       "oracle": st.mean(max(i["A"].values()) for i in T["inst"]), "th0": th0, "th1": th1}
    return out


def pval_le(b, thr):
    return float((b <= thr).mean())


def report(tag, res, P, js):
    ts = list(res); g = lambda f: [f(res[t]) for t in ts]
    A2 = g(lambda r: r["a2"]); C2 = st.mean(g(lambda r: r["c_a2"])); o = {"n": len(ts)}
    P(f"  [{tag}] n={len(ts)}; always-a0 {st.mean(g(lambda r: r['a0'])):.3f}, a1 {st.mean(g(lambda r: r['a1'])):.3f}, "
      f"a2 {st.mean(A2):.3f} (cost {C2:.2f} c); oracle {st.mean(g(lambda r: r['oracle'])):.3f}")
    fx = boot([r["fixed"][0] for r in res.values()], 1)
    for k, lab_ in (("stop0", "P-stop0"), ("stop1", "P-stop1")):
        acc = g(lambda r: r[k][0]); cost = st.mean(g(lambda r: r[k][1])); p = st.mean(g(lambda r: r[k][2]))
        if k == "stop0":
            rnd = g(lambda r: p * r["a0"] + (1 - p) * r["a2"])
        else:
            rnd = g(lambda r: p * r["a1"] + (1 - p) * r["a2"])
        ni = boot([x - y for x, y in zip(acc, A2)], 2); sup = boot([x - y for x, y in zip(acc, rnd)], 3)
        p_ni = pval_le(ni[3], -0.02); p_sup = pval_le(sup[3], 0.0)
        o[k] = {"acc": st.mean(acc), "cost": cost, "cost_saving": 1 - cost / C2, "stop_rate": p,
                "minus_a2": ni[:3], "minus_random": sup[:3], "p_noninf": p_ni, "p_sup": p_sup, "p_Hcost": max(p_ni, p_sup)}
        P(f"    {lab_}: acc {st.mean(acc):.3f}, cost {cost:.2f} c (saving {100*(1-cost/C2):.0f}%), stop rate {100*p:.0f}%; "
          f"minus a2 {100*ni[0]:+.1f} [{100*ni[1]:+.1f}, {100*ni[2]:+.1f}] pp (NI margin -2: p={p_ni:.3f}); "
          f"minus random@matched {100*sup[0]:+.1f} [{100*sup[1]:+.1f}, {100*sup[2]:+.1f}] (p={p_sup:.3f})")
    acc = g(lambda r: r["lr"][0]); cost = st.mean(g(lambda r: r["lr"][1]))
    d = boot([x - r["fixed"][0] for x, r in zip(acc, res.values())], 4)
    o["lr"] = {"acc": st.mean(acc), "cost": cost, "minus_fixed": d[:3], "p_gain": pval_le(d[3], 0.0)}
    o["fixed"] = fx[:3]
    P(f"    P-LR: acc {st.mean(acc):.3f}, cost {cost:.2f} c; minus best-fixed(train) {100*d[0]:+.1f} [{100*d[1]:+.1f}, {100*d[2]:+.1f}] pp; "
      f"best-fixed acc {fx[0]:.3f}")
    js.setdefault("phaseB", {})[tag] = o
    return o


def main():
    rep, js = [], {}
    P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    data = load()
    P("# Phase A: action oracle with null calibration")
    for name in data:
        phase_a(name, data[name], P, js)
    dev = [T for n in DEV for T in data[n]]; nA = {n: js["phaseA"][n]["n"] for n in DEV}
    exA = sum(js["phaseA"][n]["excess"] * nA[n] for n in DEV) / sum(nA.values())
    js["gateA_excess_dev"] = exA
    tier = "stop (<3 pp)" if exA < 0.03 else ("small feasibility (3-8 pp)" if exA < 0.08 else "explore (>=8 pp)")
    P(f"  Phase A gate (dev, task-weighted excess): {100*exA:.1f} pp -> {tier}")
    P("\n# Phase B: leave-one-repository-out on development")
    res = {}
    for r_ in sorted({T["repo"] for T in dev}):
        test = [T for T in dev if T["repo"] == r_]; train = [T for T in dev if T["repo"] != r_]
        res.update(evaluate(train, test))
    o = report("dev LORO", res, P, js)
    # Holm over H-acc, H-cost
    hc = min((o[k] for k in ("stop0", "stop1") if o[k]["cost_saving"] >= 0.30), key=lambda x: x["p_Hcost"], default=None)
    p_cost = hc["p_Hcost"] if hc else 1.0
    p_acc = o["lr"]["p_gain"] if (exA >= 0.03 and o["lr"]["minus_fixed"][0] >= 0.03) else 1.0
    ps = sorted([("H-cost", p_cost), ("H-acc", p_acc)], key=lambda x: x[1]); passed = {}
    for i, (h, p) in enumerate(ps):
        passed[h] = p <= 0.05 / (2 - i) and all(passed.values())
    js["holm"] = {"H-cost": [p_cost, passed["H-cost"]], "H-acc": [p_acc, passed["H-acc"]]}
    P(f"  Holm: H-cost p={p_cost:.3f} pass={passed['H-cost']}; H-acc p={p_acc:.3f} pass={passed['H-acc']}")
    P("\n# Secondary: fit on all development, apply to Verified fresh and DeepSWE (reported only)")
    for n in SEC:
        report(n, evaluate(dev, data[n]), P, js)
    sec_same = all(js["phaseB"][n][k]["minus_random"][0] > 0 for n in SEC for k in ("stop0",)) if hc else None
    go = (passed["H-cost"] or passed["H-acc"])
    js["decision"] = "GO" if go else "NO-GO"
    P(f"\n# Decision: {js['decision']} (secondary direction check for stop0 vs random: {sec_same})")
    if not QUICK:
        (R / "v6_phaseA.txt").write_text("\n".join(rep) + "\n")
        (R / "v6_phaseA.json").write_text(json.dumps(js, indent=1, default=lambda x: None))


if __name__ == "__main__":
    main()
