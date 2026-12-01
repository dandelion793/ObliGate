"""Consensus among candidates (plan: formalspec-paper/experiments/m4_consensus/PLAN.md). No LLM or Docker, no labels in scores.

Usage: python3 m4/consensus_eval.py <m4 dir> <task list json> <oracle jsonl> <judge jsonl>
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from driver import sample_candidates  # noqa: E402
from eval import BALANCED, arm_scores, bootstrap, within_auc  # noqa: E402
from failure_eval import repo  # noqa: E402
from literal_eval import lines  # noqa: E402
from oracle import load_probes  # noqa: E402
from v2_eval import N_SUBSETS, evidence, select  # noqa: E402


def edits(patch):
    a, d = lines(patch)
    return {("+", l.strip()) for l in a.splitlines() if len(l.strip()) >= 4} | {("-", l.strip()) for l in d.splitlines() if len(l.strip()) >= 4}


def jaccard(x, y):
    return len(x & y) / len(x | y) if x | y else 0.0


def diff_consensus(targets, others):
    """Mean edit similarity of each target to the other patches in `others` (a list of edit sets)."""
    out = {}
    for c, x in targets.items():
        o = list(others)
        o.remove(x)
        out[c] = st.mean(jaccard(x, y) for y in o) if o else 0.0
    return out


def output_consensus(varying, rows, S):
    """Mean share of the other candidates in S that gave the same probe output."""
    out = {}
    for c in S:
        xs = []
        for p in varying:
            if rows[c]["status"] != "OK" or p not in rows[c].get("obs", {}):
                continue
            o = [rows[d]["obs"][p]["out"] for d in S if d != c and rows[d]["status"] == "OK" and p in rows[d].get("obs", {})]
            if o:
                xs.append(sum(v == rows[c]["obs"][p]["out"] for v in o) / len(o))
        out[c] = st.mean(xs) if xs else 0.0
    return out


def main():
    D, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    run = D / "run"
    orc = by_task(sys.argv[3])
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    per = {}
    for t in tasks:
        pd = run / "tasks" / t / "probes"
        rej, _ = evidence(pd, orc.get(t, {}))
        varying, rows, _, _ = load_probes(pd)
        pat = {c["cid"]: c["patch"] for c in sample_candidates(t, run)}
        bal = [c for c in BALANCED if c in rows and c in pat]
        lab = {c: rows[c]["label"] for c in bal}
        pools = json.loads((run / "candidates" / f"{t}.json").read_text())
        full = [edits(p) for p in pools["correct"] + pools["incorrect"]]
        ed = {c: edits(pat[c]) for c in bal}
        crows = [r for r in map(json.loads, (run / "tasks" / t / "candidates.jsonl").open()) if r["cid"] in BALANCED]
        A4 = arm_scores(run / "tasks" / t, crows)["A4_obligate"]
        J = {c: judge.get((t, c), {}).get("p_correct") for c in bal}
        E = {c: rej.get(c, 0) for c in bal}
        Dfull = diff_consensus(ed, full + [e for e in ed.values() if e not in full])

        def base(S):
            sub = {c: ed[c] for c in S}
            return {"J": J, "E": E, "A4": {c: A4.get(c) for c in bal}, "Dfull": Dfull,
                    "Dgroup": diff_consensus(sub, list(sub.values())), "Cgroup": output_consensus(varying, rows, S)}
        arms = {"F(E,J)": ("E", "J"), "F(A4,J)": ("A4", "J"), "F(Dfull,J)": ("Dfull", "J"), "F(Dgroup,J)": ("Dgroup", "J"),
                "F(Cgroup,J)": ("Cgroup", "J"), "F(Dfull,F(A4,J))": ("Dfull", "A4", "J"), "F(Dfull,F(E,J))": ("Dfull", "E", "J")}

        def score(k, S):
            b = base(S)
            if k in b:
                return {c: b[k][c] for c in S}
            p = arms[k]
            f = fuse({c: b[p[-2]][c] for c in S}, {c: b[p[-1]][c] for c in S})
            return fuse({c: b[p[0]][c] for c in S}, f) if len(p) == 3 else f
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in bal if lab[c] == 1], [c for c in bal if lab[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(N_SUBSETS)]
        keys = ("J", "E", "A4", "Dfull", "Dgroup", "Cgroup", *arms)
        per[t] = {k: within_auc(score(k, bal), lab, BALANCED) for k in keys}
        per[t].update({f"sel:{k}": st.mean(select(score(k, S), lab, S) for S in subs) for k in keys})
        per[t]["pool"] = len(full)
    print(f"tasks {len(tasks)}; median full pool {st.median(per[t]['pool'] for t in tasks)}")
    print("arm               AUC [CI]                 selection")
    for k in ("J", "A4", "E", "Dfull", "Dgroup", "Cgroup", "F(A4,J)", "F(E,J)", "F(Dfull,J)", "F(Dgroup,J)", "F(Cgroup,J)", "F(Dfull,F(A4,J))", "F(Dfull,F(E,J))"):
        x = [per[t][k] for t in tasks]; lo, hi = bootstrap(x)
        print(f"{k:17s} {st.mean(x):.3f} [{lo:.3f}, {hi:.3f}]   {st.mean(per[t]['sel:' + k] for t in tasks):.3f}")
    print("\nDifferences:")
    for a, b in (("F(Dfull,J)", "J"), ("F(Dgroup,J)", "J"), ("F(Cgroup,J)", "J"), ("F(Dfull,J)", "F(A4,J)"), ("F(Dfull,F(A4,J))", "F(A4,J)"), ("F(Dfull,F(E,J))", "F(E,J)")):
        x = [per[t][a] - per[t][b] for t in tasks]; lo, hi = bootstrap(x)
        print(f"  {a} - {b}: {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    print("\nPer repository (AUC; gain F(Dfull,J) - J):")
    pos = 0
    for r in ("ansible", "openlibrary", "qutebrowser"):
        ts = [t for t in tasks if repo(t) == r]
        if len(ts) < 3:
            continue
        x = [per[t]["F(Dfull,J)"] - per[t]["J"] for t in ts]; lo, hi = bootstrap(x); pos += st.mean(x) > 0
        print(f"  {r} n={len(ts)}: Dfull {st.mean(per[t]['Dfull'] for t in ts):.3f}, Cgroup {st.mean(per[t]['Cgroup'] for t in ts):.3f}, J {st.mean(per[t]['J'] for t in ts):.3f}, gain {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    g = st.mean(per[t]["F(Dfull,J)"] - per[t]["J"] for t in tasks)
    print(f"\nGo rule: F(Dfull,J) - J {g:+.3f}, positive repositories {pos}: {'GO' if g >= 0.02 and pos >= 2 else 'NO GO'}")


if __name__ == "__main__":
    main()
