import json, random, statistics as st, sys
from pathlib import Path
L = Path("/ARTIFACT/formalspec-agentbench/leakfree_v2")
sys.path[:0] = [str(L / "m4"), str(L)]
from v3_eval import X, CONTESTED, rows_by_task, verdicts, score, boot
from v2_eval import N_SUBSETS, select
from dev_adjudication_eval import fuse
from redesign_offline import lex
V = X / "v3_dev"

def task_signals(sets, t, pool):
    Es, cons, info = [], [], 0
    rows0 = None
    for run, q in sets:
        pd = run / "tasks" / t / "probes"
        varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
        rows0 = rows0 or rows
        S = pool(rows); lab = {c: rows[c]["label"] for c in S}
        E, cn, n_inf, _, _ = score(S, rows, varying, ver, lab)
        Es.append(E); cons.append(cn); info += n_inf
    return rows0, Es, cons, info

def arms(S, Es, cons, J, lab):
    E = {c: sum(e[c] for e in Es) for c in S}
    C = {c: st.mean(x[c] for x in cons) for c in S}
    Jx = {c: J.get(c) for c in S}
    return {"E": select(E, lab, S), "F(E,J)": select(fuse(E, Jx), lab, S), "Lex(E,J)": select(lex(E, Jx), lab, S),
            "Lex(E,Cons,J)": select(lex(E, C, Jx), lab, S)}

def run(name, configs, tasks, judge, pro):
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    res = {}
    for cname, sets in configs.items():
        sets = [(r, rows_by_task(o, False)) for r, o in sets]
        per = {}; cov = 0
        for t in tasks:
            if pro:
                pool = lambda rows: sorted(c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8)
            else:
                pool = lambda rows: sorted(rows)
            rows, Es, cons, info = task_signals(sets, t, pool)
            cov += info > 0
            S = pool(rows); lab = {c: rows[c]["label"] for c in S}; J = {c: jd.get((t, c)) for c in S}
            if pro:
                C = sorted(c for c in S if lab[c]); W = sorted(c for c in S if not lab[c])
                if not C or not W: continue
                rng = random.Random(f"{t}-v2")
                subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
                rs = [arms(s, Es, cons, J, lab) for s in subs]
                per[t] = {k: st.mean(r[k] for r in rs) for k in rs[0]}
            else:
                per[t] = arms(S, Es, cons, J, lab)
        res[cname] = per
        m = {a: st.mean(per[t][a] for t in per) for a in per[next(iter(per))]}
        print(f"{name:8s} {cname:14s} evidence {cov:3d}  " + "  ".join(f"{a} {v:.3f}" for a, v in m.items()))
    base = res["control"]
    for cname in res:
        if cname == "control": continue
        for a in ("E", "F(E,J)", "Lex(E,J)"):
            mm, lo, hi = boot([res[cname][t][a] - base[t][a] for t in base])
            print(f"   {cname} - control {a:9s} {mm:+.3f} [{lo:+.3f}, {hi:+.3f}]")

run("Verified", {"control": [(V / "run_generic", V / "oracle_generic.jsonl")],
                 "S4": [(V / "run_diff", V / "oracle_diff.jsonl")],
                 "control+S4": [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")]},
    CONTESTED, X / "m7_genreq_verified/judge.jsonl", False)
T = json.load(open(X / "m4_decisive/test_done.json"))
run("Pro", {"control": [(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl")],
            "S4": [(V / "run_diff_pro", V / "oracle_diff_pro.jsonl")],
            "control+S4": [(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")]},
    T, X / "m4_decisive/test_judge.jsonl", True)
