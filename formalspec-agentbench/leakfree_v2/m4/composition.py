"""Candidate correctness prevalence experiment (plan: obligate_experiments/PLAN_composition.md). Offline.
Usage: VERIFIED=1 python3 m4/composition.py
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
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import CONTESTED, X, boot, rows_by_task, score, verdicts  # noqa: E402

V = X / "v3_dev"; F3 = X / "v3_frozen"
SEL = ("F(E_union,J)", "E_union", "F(E_generic,J)", "J")


def load(sets, judge, tasks, pro):
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    qs = [(r, rows_by_task(o, False)) for r, o in sets]
    D = {}
    for t in tasks:
        parts = []
        for run, q in qs:
            parts.append(verdicts(run / "tasks" / t / "probes", q.get(t, {}), 0))
        rows = parts[0][1]
        pool = sorted(c for c in rows if rows[c]["status"] == "OK" and (not pro or (c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8)))
        D[t] = {"parts": parts, "pool": pool, "lab": {c: rows[c]["label"] for c in pool},
                "J": {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in pool}}
    return D


def evaluate(r, S):
    lab = {c: r["lab"][c] for c in S}; J = {c: r["J"][c] for c in S}
    Es = []
    for varying, rows, base, ver in r["parts"]:
        Es.append(score(S, rows, varying, ver, lab)[0])
    Eg = Es[0]; Eu = {c: sum(e[c] for e in Es) for c in S}
    acc = {"F(E_union,J)": select(fuse(Eu, J), lab, S), "E_union": select(Eu, lab, S),
           "F(E_generic,J)": select(fuse(Eg, J), lab, S), "J": select(J, lab, S)}
    b, a = acc["F(E_generic,J)"], acc["F(E_union,J)"]
    return acc | {"leader_correct": b, "benef": max(a - b, 0), "harm": max(b - a, 0)}


def summarize(name, per_k, label="k"):
    print(f"\n== {name}")
    hdr = f"  {label}  n   " + "  ".join(f"{s:>14s}" for s in SEL) + "   NormLift(F)  leader_ok  benef  harm   net"
    print(hdr)
    out = {}
    for k in (1, 2, 3):
        rows = per_k.get(k, {})
        if not rows:
            continue
        m = {s: st.mean(v[s] for v in rows.values()) for s in SEL}
        lift = {s: m[s] - k / 4 for s in SEL}
        nl = lift["F(E_union,J)"] / (1 - k / 4)
        lo = st.mean(v["leader_correct"] for v in rows.values()); be = st.mean(v["benef"] for v in rows.values()); ha = st.mean(v["harm"] for v in rows.values())
        out[k] = {"n": len(rows), "acc": m, "lift": lift, "normlift": nl, "leader": lo, "benef": be, "harm": ha}
        print(f"  {k}  {len(rows):3d}  " + "  ".join(f"{m[s]:.3f} ({lift[s]:+.3f})" for s in SEL) +
              f"   {nl:+.3f}       {lo:.3f}    {be:.3f}  {ha:.3f}  {be - ha:+.3f}")
    return out


def main():
    rng0 = random.Random(0)
    # ---- Pro same-task composition
    tasks = json.load(open(X / "m4_decisive/test_done.json"))
    D = load([(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")],
             X / "m4_decisive/test_judge.jsonl", tasks, True)
    per_k = {1: {}, 2: {}, 3: {}}
    for t, r in D.items():
        C = [c for c in r["pool"] if r["lab"][c]]; W = [c for c in r["pool"] if not r["lab"][c]]
        if len(C) < 3 or len(W) < 3:
            continue
        rng = random.Random(f"comp-{t}"); rng.shuffle(C); rng.shuffle(W)
        for k in (1, 2, 3):
            res = []
            for i in range(60):
                S = sorted({C[(i * k + j) % len(C)] for j in range(k)} | {W[(i * (4 - k) + j) % len(W)] for j in range(4 - k)})
                if len(S) != 4:
                    continue
                res.append(evaluate(r, S))
            per_k[k][t] = {key: st.mean(x[key] for x in res) for key in res[0]}
    J_OUT = {}
    pro = summarize(f"Pro same-task composition ({len(per_k[1])} tasks, 60 balanced subsets per task and k)", per_k)
    ts = list(per_k[1])
    for s in SEL:
        d = [(per_k[1][t][s] - 0.25) - (per_k[3][t][s] - 0.75) for t in ts]
        m, lo, hi = boot(d)
        print(f"  Lift(1+3) - Lift(3+1) {s:14s}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}]  tasks positive {sum(x > 0 for x in d)}/{len(d)}")
        J_OUT.setdefault("pro_diff", {})[s] = {"mean": m, "lo": lo, "hi": hi, "pos": sum(x > 0 for x in d), "n": len(d)}
    d_primary = [(per_k[1][t]["F(E_union,J)"] - 0.25) - (per_k[3][t]["F(E_union,J)"] - 0.75) for t in ts]
    # ---- Verified stratification
    ver = {}
    for name, sets, judge, tl in (("Verified dev 92", [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")], X / "m7_genreq_verified/judge.jsonl", CONTESTED),
                                  ("Verified fresh 68", [(F3 / "run_generic", F3 / "pooled68/oracle_generic.jsonl"), (F3 / "run_diff", F3 / "pooled68/oracle_diff.jsonl")], F3 / "pooled68/judge.jsonl", json.load(open(F3 / "fresh_tasks.json")))):
        Dv = load(sets, judge, tl, False)
        pk = {1: {}, 2: {}, 3: {}}
        for t, r in Dv.items():
            k = sum(r["lab"].values())
            if k in pk and len(r["pool"]) == 4:
                pk[k][t] = evaluate(r, r["pool"])
        ver[name] = (summarize(name + " (stratified by k)", pk), pk)
        g1 = [v["F(E_union,J)"] - 0.25 for v in pk[1].values()]; g3 = [v["F(E_union,J)"] - 0.75 for v in pk[3].values()]
        bs = []
        rr = random.Random(0)
        for _ in range(10000):
            bs.append(st.mean(rr.choice(g1) for _ in g1) - st.mean(rr.choice(g3) for _ in g3))
        bs.sort()
        print(f"  Lift(k=1) - Lift(k=3) F(E_union,J): {st.mean(g1) - st.mean(g3):+.3f} [{bs[250]:+.3f}, {bs[9750]:+.3f}]  (n1={len(g1)}, n3={len(g3)})")
        J_OUT.setdefault("ver_diff", {})[name] = {"mean": st.mean(g1) - st.mean(g3), "lo": bs[250], "hi": bs[9750]}
        ver[name] += (st.mean(g1) - st.mean(g3),)
    m, lo, hi = boot(d_primary)
    supported = m > 0 and lo > 0 and all(v[2] > 0 for v in ver.values()) and sum(x > 0 for x in d_primary) / len(d_primary) > 0.5
    print(f"\nDecision rule: {'SUPPORTED' if supported else 'NOT SUPPORTED'} (Pro {m:+.3f} [{lo:+.3f},{hi:+.3f}]; "
          + "; ".join(f"{n} {v[2]:+.3f}" for n, v in ver.items()) + ")")
    # ---- reweighting
    L = {k: pro[k]["lift"]["F(E_union,J)"] for k in pro}
    for name, (summ, pk, _) in ver.items():
        n = {k: len(pk[k]) for k in pk}; N = sum(n.values())
        pred = sum(n[k] / N * L[k] for k in L)
        obs = st.mean([v["F(E_union,J)"] - k / 4 for k in pk for v in pk[k].values()])
        share = (L[1] - pred) / (L[1] - obs) if L[1] != obs else float("nan")
        J_OUT.setdefault("reweight", {})[name] = {"pred": pred, "obs": obs, "pro13": L[1], "share": share}
        print(f"  reweight Pro per-k Lift to {name} k-mix {n}: predicted Lift {pred:+.3f}; observed {obs:+.3f}; Pro 1+3 Lift {L[1]:+.3f}; "
              f"share of gap removed {share:.0%}")
    _dump(J_OUT, pro, ver)


def _dump(J_OUT, pro, ver):
    J_OUT["pro"] = {str(k): v for k, v in pro.items()}
    J_OUT["verified"] = {n: {str(k): v for k, v in s.items()} for n, (s, pk, _) in ver.items()}
    (X / "obligate_experiments/results/composition.json").write_text(json.dumps(J_OUT, indent=1))


if __name__ == "__main__":
    main()
