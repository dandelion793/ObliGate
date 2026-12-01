"""Ablation table for the ObliGate v3 steps (plan: formalspec-paper/experiments/v3_dev/PLAN.md). No LLM calls.

Steps: S0 = v2 checker verdicts; S1 = decidability-gated verdicts (checker_v3); S2 = S1 + base-consistency gate.
Aggregations: E alone, F(E,J) (v2 rank fusion), Lex(E,J) (S3), Lex(E,Cons,J) (S3c).
Usage: python3 m4/v3_eval.py <v3_dev dir>
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from dev_adjudication_eval import fuse  # noqa: E402
from oracle import load_probes  # noqa: E402
from redesign_offline import lex  # noqa: E402
from v2_eval import N_SUBSETS, select  # noqa: E402

X = Path("/ARTIFACT/formalspec-paper/experiments")
CONTESTED = json.load(open("/ARTIFACT/datasets/testgrad_setting/contested.json"))


def rows_by_task(path, v3):
    q = {}
    for r in map(json.loads, open(path)):
        q.setdefault(r["instance_id"], {})[r["probe"]] = r
    return q


def verdicts(pd, q, step):
    """probe -> (accepted outputs, kind) for the probes counted at this step."""
    varying, rows, base, _ = load_probes(pd)
    out = {}
    for p in varying:
        tag, b = base[p]["tag"], base[p]["out"]
        if tag == "PRESERVE" and b.startswith("RET "):
            out[p] = ({b}, "preserve"); continue
        if p not in q:
            continue
        r = q[p]
        if step >= 1 and not r.get("determined"):
            continue
        ok = set(r["checker_ok"])
        if not ok:
            continue
        if step >= 2 and tag != "PRESERVE" and b in ok:
            outs = {rows[c]["obs"][p]["out"] for c in rows if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
            if outs - ok:  # accepts the unchanged result while rejecting some candidate
                continue
        out[p] = (ok, "checker")
    return varying, rows, base, out


def score(S, rows, varying, ver, lab):
    E = {c: 0 for c in S}; n_inf = 0; helpful = harmful = 0; agree = {c: [] for c in S}
    for p in varying:
        o = {c: rows[c]["obs"][p]["out"] for c in S if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
        if len(set(o.values())) >= 2:
            for c, x in o.items():
                others = [y for y in o if y != c]
                agree[c].append(sum(o[y] == x for y in others) / len(others))
        if p not in ver:
            continue
        v = {c: x in ver[p][0] for c, x in o.items()}
        if len(set(v.values())) < 2:
            continue
        n_inf += 1
        nc = sum(lab[c] for c in v); nw = len(v) - nc
        fw = sum(not v[c] for c in v if not lab[c]) / max(nw, 1); fc = sum(not v[c] for c in v if lab[c]) / max(nc, 1)
        helpful += fw > fc; harmful += fc > fw
        for c, good in v.items():
            E[c] -= not good
    cons = {c: (st.mean(a) if a else 0.0) for c, a in agree.items()}
    return E, cons, n_inf, helpful, harmful


def arms(S, rows, varying, ver, lab, J):
    E, cons, n_inf, h, x = score(S, rows, varying, ver, lab)
    Jx = {c: J.get(c) for c in S}
    sel = {"E": select(E, lab, S), "F(E,J)": select(fuse(E, Jx), lab, S), "Lex(E,J)": select(lex(E, Jx), lab, S),
           "Lex(E,Cons,J)": select(lex(E, cons, Jx), lab, S), "Random": st.mean(lab[c] for c in S)}
    return sel, n_inf, h, x


def boot(d):
    rng = random.Random(0)
    bs = sorted(st.mean(rng.choice(d) for _ in d) for _ in range(10000))
    return st.mean(d), bs[250], bs[9750]


def dataset(name, run, s0, s1, judge, tasks, pro):
    q0, q1 = rows_by_task(s0, False), rows_by_task(s1, True)
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    per = {k: {} for k in ("S0", "S1", "S2")}; probe = {k: [0, 0, 0, 0] for k in per}
    for t in tasks:
        pd = run / "tasks" / t / "probes"
        if not (pd / "cands.jsonl").exists():
            continue
        for step, key, q in ((0, "S0", q0), (1, "S1", q1), (2, "S2", q1)):
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), step)
            if pro:
                bal = [c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8]
                lab = {c: rows[c]["label"] for c in bal}
                C = sorted(c for c in bal if lab[c]); W = sorted(c for c in bal if not lab[c])
                if not C or not W:
                    continue
                _, n_inf, h, x = arms(sorted(bal), rows, varying, ver, lab, {})  # probe-level quality on the pool
                rng = random.Random(f"{t}-v2")
                subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
                J = {c: jd.get((t, c)) for c in bal}
                rs = [arms(S, rows, varying, ver, lab, J)[0] for S in subs]
                sel = {k: st.mean(r[k] for r in rs) for k in rs[0]}
            else:
                S = sorted(rows); lab = {c: rows[c]["label"] for c in S}
                sel, n_inf, h, x = arms(S, rows, varying, ver, lab, {c: jd.get((t, c)) for c in S})
            per[key][t] = sel
            probe[key][0] += n_inf; probe[key][1] += h; probe[key][2] += x; probe[key][3] += n_inf > 0
    ts = list(per["S0"])
    print(f"\n== {name} (tasks {len(ts)}; random {st.mean(per['S0'][t]['Random'] for t in ts):.3f})")
    print(f"  {'step':4s} {'inf.probes':>10s} {'helpful':>8s} {'harmful':>8s} {'tasks w/ ev':>11s}   "
          f"{'E':>6s} {'F(E,J)':>7s} {'Lex(E,J)':>9s} {'Lex(E,Cons,J)':>14s}")
    for k in per:
        n, h, x, cov = probe[k]
        m = {a: st.mean(per[k][t][a] for t in ts) for a in ("E", "F(E,J)", "Lex(E,J)", "Lex(E,Cons,J)")}
        print(f"  {k:4s} {n:10d} {h:8d} {x:8d} {cov:11d}   {m['E']:6.3f} {m['F(E,J)']:7.3f} {m['Lex(E,J)']:9.3f} {m['Lex(E,Cons,J)']:14.3f}")
    print("  paired changes (mean [95% CI]):")
    for a, b, arm in (("S1", "S0", "E"), ("S2", "S1", "E"), ("S2", "S0", "E"), ("S2", "S0", "F(E,J)")):
        m, lo, hi = boot([per[a][t][arm] - per[b][t][arm] for t in ts])
        print(f"    {arm:13s} {a} - {b}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    for arm in ("Lex(E,J)", "Lex(E,Cons,J)"):
        m, lo, hi = boot([per["S2"][t][arm] - per["S2"][t]["F(E,J)"] for t in ts])
        print(f"    S2 {arm} - S2 F(E,J): {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    return per


def main():
    d = Path(sys.argv[1])
    dataset("D-V7 Verified, Qwen probes, generated requirements", X / "m5_verified/run", X / "m7_genreq_verified/oracle.jsonl",
            d / "s1_v7.jsonl", X / "m7_genreq_verified/judge.jsonl", CONTESTED, False)
    dataset("D-V8 Verified, GLM probes, generated requirements", X / "m8_glm_verified/run", X / "m8_glm_verified/oracle.jsonl",
            d / "s1_v8.jsonl", X / "m8_glm_verified/judge.jsonl", CONTESTED, False)
    dataset("D-P Pro test, Qwen probes, official requirements (1+3 subsets)", X / "m4_decisive/run",
            X / "m4_decisive/test_oracle.jsonl", d / "s1_p.jsonl", X / "m4_decisive/test_judge.jsonl",
            json.load(open(X / "m4_decisive/test_done.json")), True)


if __name__ == "__main__":
    main()
