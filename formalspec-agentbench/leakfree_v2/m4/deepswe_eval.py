"""DeepSWE independent check evaluation (plan: experiments/v3_deepswe/PLAN.md). No LLM.
Usage: python3 m4/deepswe_eval.py <v3_deepswe dir>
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
from v2_eval import N_SUBSETS, select  # noqa: E402
from v3_eval import boot, rows_by_task, score, verdicts  # noqa: E402


def main():
    d = Path(sys.argv[1]); tasks = json.load(open(d / "run_generic/tasks.json"))
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(d / "judge.jsonl"))}
    q = {v: rows_by_task(d / f"oracle_{v}.jsonl", False) for v in ("generic", "diff")}
    per, skipped, cov = {}, [], {"generic": 0, "union": 0}
    for t in tasks:
        Es, ninf, rows0, ok = {}, {}, None, True
        for v in ("generic", "diff"):
            pd = d / f"run_{v}" / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
                ok = False; break
            varying, rows, base, ver = verdicts(pd, q[v].get(t, {}), 0)
            rows0 = rows0 or rows
            bal = sorted(c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8)
            lab = {c: rows[c]["label"] for c in bal}
            Es[v], _, ninf[v], _, _ = score(bal, rows, varying, ver, lab)
        if not ok:
            skipped.append((t, "no probes")); continue
        bal = sorted(Es["generic"]); lab = {c: rows0[c]["label"] for c in bal}
        C = [c for c in bal if lab[c]]; W = [c for c in bal if not lab[c]]
        if not C or not W:
            skipped.append((t, "pool not mixed")); continue
        cov["generic"] += ninf["generic"] > 0; cov["union"] += ninf["generic"] + ninf["diff"] > 0
        J = {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in bal}
        Eu = {c: Es["generic"][c] + Es["diff"][c] for c in bal}
        rng = random.Random(f"{t}-v2")
        subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
        rs = []
        for S in subs:
            l = {c: lab[c] for c in S}; j = {c: J[c] for c in S}; eg = {c: Es["generic"][c] for c in S}; eu = {c: Eu[c] for c in S}
            rs.append({"Random": st.mean(l.values()), "J": select(j, l, S), "E_generic": select(eg, l, S),
                       "F(E_generic,J)": select(fuse(eg, j), l, S), "E_union": select(eu, l, S), "F(E_union,J)": select(fuse(eu, j), l, S)})
        per[t] = {k: st.mean(r[k] for r in rs) for k in rs[0]}
    ts = list(per)
    print(f"tasks evaluated {len(ts)} / {len(tasks)}; skipped {skipped}")
    print(f"tasks with probe evidence: generic {cov['generic']}, union {cov['union']}")
    for a in per[ts[0]]:
        print(f"  {a:15s} {st.mean(per[t][a] for t in ts):.3f}")
    rule = lambda m, lo: "CONFIRMED" if lo > 0 else ("CONSISTENT" if m > 0 else "NOT CONFIRMED")
    for h, a, b in (("H1", "F(E_union,J)", "Random"), ("H2", "F(E_union,J)", "J"), ("H3", "F(E_generic,J)", "Random")):
        m, lo, hi = boot([per[t][a] - per[t][b] for t in ts])
        print(f"{h}: {a} - {b}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {rule(m, lo)}")
    m, lo, hi = boot([per[t]["E_union"] - per[t]["Random"] for t in ts])
    print(f"also: E_union - Random {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    main()
