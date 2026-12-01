"""ObliGate v3 frozen confirmation on fresh Verified tasks (plan: formalspec-paper/experiments/v3_frozen/PLAN.md). No LLM.

Usage: python3 m4/v3_frozen_eval.py <v3_frozen dir> <task list json>
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import boot, rows_by_task, score, verdicts  # noqa: E402


def toks(o):
    """Sum prompt/completion token counts anywhere in a nested record."""
    p = c = 0
    if isinstance(o, dict):
        if "prompt_tokens" in o or "prompt" in o and isinstance(o.get("prompt"), int):
            return o.get("prompt_tokens", o.get("prompt", 0)), o.get("completion_tokens", o.get("completion", 0))
        for v in o.values():
            a, b = toks(v); p += a; c += b
    elif isinstance(o, list):
        for v in o:
            a, b = toks(v); p += a; c += b
    return p, c


def main():
    d, tasks = Path(sys.argv[1]), json.load(open(sys.argv[2]))
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(d / "judge.jsonl"))}
    q = {v: rows_by_task(d / f"oracle_{v}.jsonl", False) for v in ("generic", "diff")}
    per, miss, cov = {}, [], {"generic": 0, "union": 0}
    for t in tasks:
        sig, rows = {}, None
        for v in ("generic", "diff"):
            pd = d / f"run_{v}" / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
                break
            varying, rows, base, ver = verdicts(pd, q[v].get(t, {}), 0)
            S = sorted(rows); lab = {c: rows[c]["label"] for c in S}
            E, _, n_inf, _, _ = score(S, rows, varying, ver, lab)
            sig[v] = (E, n_inf)
        tg = d / "testgrad" / t / "result.json"
        if len(sig) < 2:
            miss.append(t); continue
        S = sorted(rows); lab = {c: rows[c]["label"] for c in S}; J = {c: jd.get((t, c)) for c in S}
        Eg = sig["generic"][0]; Eu = {c: Eg[c] + sig["diff"][0][c] for c in S}
        cov["generic"] += sig["generic"][1] > 0; cov["union"] += sig["generic"][1] + sig["diff"][1] > 0
        T = json.loads(tg.read_text())["scores"] if tg.exists() else None
        per[t] = {"Random": st.mean(lab.values()), "J": select(J, lab, S), "E_generic": select(Eg, lab, S),
                  "F(E_generic,J)": select(fuse(Eg, J), lab, S), "E_union": select(Eu, lab, S),
                  "F(E_union,J)": select(fuse(Eu, J), lab, S), "TestGRAD": select(T, lab, S) if T else None}
    ts = list(per)
    tg_ts = [t for t in ts if per[t]["TestGRAD"] is not None]
    print(f"tasks evaluated {len(ts)} / {len(tasks)}; missing probes {miss}; with TestGRAD result {len(tg_ts)}")
    print(f"tasks with probe evidence: generic {cov['generic']}, union {cov['union']}")
    for a in per[ts[0]]:
        if a == "TestGRAD":
            print(f"  {a:15s} {st.mean(per[t][a] for t in tg_ts):.3f}   (on {len(tg_ts)} tasks; F(E_union,J) on same: "
                  f"{st.mean(per[t]['F(E_union,J)'] for t in tg_ts):.3f}, Random {st.mean(per[t]['Random'] for t in tg_ts):.3f})")
        else:
            print(f"  {a:15s} {st.mean(per[t][a] for t in ts):.3f}")
    rule = lambda m, lo: "CONFIRMED" if lo > 0 else ("CONSISTENT" if m > 0 else "NOT CONFIRMED")
    for h, b in (("H1", "Random"), ("H2", "TestGRAD"), ("H3", "F(E_generic,J)")):
        sub = tg_ts if b == "TestGRAD" else ts
        m, lo, hi = boot([per[t]["F(E_union,J)"] - per[t][b] for t in sub])
        print(f"{h}: F(E_union,J) - {b}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {rule(m, lo)}   (n={len(sub)})")
    m, lo, hi = boot([per[t]["E_union"] - per[t]["Random"] for t in ts])
    print(f"post hoc (not a hypothesis): E_union - Random: {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    for k in (1, 2, 3):
        sub = [t for t in ts if round(per[t]["Random"] * 4) == k]
        if sub:
            print(f"  {k} of 4 correct (n={len(sub)}): " + "  ".join(f"{a} {st.mean(per[t][a] for t in sub):.3f}"
                                                               for a in ("Random", "E_union", "F(E_union,J)")))
    # cost per task
    ts = tg_ts
    ob = [sum(toks(json.loads((d / f"run_{v}/tasks/{t}/probes/gen.json").read_text())["tokens"])[i] for v in ("generic", "diff"))
          for t in ts for i in (0,)]
    tgp, tgc, wall = [], [], []
    for t in ts:
        p = c = 0
        f = d / "testgrad" / t / "steps.jsonl"
        if f.exists():
            for line in f.open():
                a, b = toks(json.loads(line).get("tokens", {})); p += a; c += b
        a, b = toks(json.loads((d / "testgrad" / t / "result.json").read_text()).get("checker", {}))
        tgp.append(p + a); tgc.append(c + b)
        wall.append(json.loads((d / "testgrad" / t / "result.json").read_text()).get("wall_seconds"))
    print(f"probe-generation prompt tokens per task (both sets): mean {st.mean(ob):,.0f}")
    print(f"TestGRAD tokens per task: prompt {st.mean(tgp):,.0f}, completion {st.mean(tgc):,.0f}; "
          f"wall {st.mean(w for w in wall if w):,.0f} s")


if __name__ == "__main__":
    main()
