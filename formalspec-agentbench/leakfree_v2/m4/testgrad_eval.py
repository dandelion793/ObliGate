"""Evaluate the TestGRAD reimplementation against M4 arms (plan: formalspec-paper/experiments/m6_testgrad_pro/PLAN.md).

Same subsets, metrics, and bootstrap as m4/v2_eval.py. No LLM calls.
Usage: python3 m4/testgrad_eval.py <run dir> <task list json> <oracle jsonl> <judge jsonl> <testgrad out dir>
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
from eval import BALANCED, arm_scores, bootstrap, within_auc  # noqa: E402
from v2_eval import N_SUBSETS, evidence, select  # noqa: E402

ARMS = ("T", "J", "F(E,J)", "F(A4,J)", "F(T,J)", "F(T,F(E,J))")
repo = lambda t: t.split("__")[1].split("-")[0]


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    q: dict = {}
    for r in map(json.loads, Path(sys.argv[3]).open()):
        q.setdefault(r["instance_id"], {})[r["probe"]] = r
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    tg = Path(sys.argv[5])
    per, meta, missing = {}, {}, []
    for t in tasks:
        f = tg / t / "result.json"
        if not f.exists():
            missing.append(t); continue
        res = json.loads(f.read_text())
        td = run / "tasks" / t
        rows = [r for r in map(json.loads, (td / "candidates.jsonl").open()) if r["cid"] in BALANCED]
        labels = {r["cid"]: r["label"] for r in rows}
        J = {c: judge.get((t, c), {}).get("p_correct") for c in labels}
        E, _ = evidence(td / "probes", q.get(t, {}))
        E = {c: E.get(c) for c in labels}
        A4 = arm_scores(td, rows)["A4_obligate"]
        T = {c: res["scores"].get(c) for c in labels}
        FEJ = fuse(E, J)
        arms = {"T": T, "J": J, "F(E,J)": FEJ, "F(A4,J)": fuse(A4, J), "F(T,J)": fuse(T, J), "F(T,F(E,J))": fuse(T, FEJ)}
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in labels if labels[c] == 1], [c for c in labels if labels[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(N_SUBSETS)]
        out = {k: within_auc(s, labels, BALANCED) for k, s in arms.items()}
        for k in ("T", "J"):
            out[f"sel:{k}"] = st.mean(select(arms[k], labels, S) for S in subs)
        # fused arms re-fuse inside each subset, as v2_eval.fused_select does
        for k, (a, b) in {"F(E,J)": (E, J), "F(A4,J)": (A4, J), "F(T,J)": (T, J)}.items():
            out[f"sel:{k}"] = st.mean(select(fuse({c: a.get(c) for c in S}, {c: b.get(c) for c in S}), labels, S) for S in subs)
        out["sel:F(T,F(E,J))"] = st.mean(
            select(fuse({c: T.get(c) for c in S}, fuse({c: E.get(c) for c in S}, {c: J.get(c) for c in S})), labels, S)
            for S in subs)
        diffset = set(res["verdicts"])
        steps = [json.loads(l) for l in (tg / t / "steps.jsonl").open()]
        last = steps[-1]["nodes"] if steps else {}

        def separated(S):  # some checked node has different outcomes inside the subset
            return any(len({last.get(c, {}).get(n) == "PASS" for c in S}) == 2 for n in diffset)
        out["sub_diff"] = st.mean(separated(S) for S in subs)
        per[t] = out
        meta[t] = {"loss": res["loss"], "steps": res["steps"], "tokens": sum(s["tokens"]["prompt"] + s["tokens"]["completion"] for s in steps)}
    ts = list(per)
    print(f"tasks {len(ts)} / {len(tasks)} (missing {len(missing)})")
    print(f"loss reached 0: {sum(meta[t]['loss'] == 0 for t in ts)}/{len(ts)}; steps when reached: "
          f"{sorted(meta[t]['steps'] for t in ts if meta[t]['loss'] == 0)}")
    print(f"share of subsets with a separating checked node: {st.mean(per[t]['sub_diff'] for t in ts):.3f}")
    print(f"mean optimizer tokens per task: {st.mean(meta[t]['tokens'] for t in ts):,.0f}")

    def row(k, xs_t):
        xs = [per[t][k] for t in xs_t]
        lo, hi = bootstrap(xs)
        return f"{st.mean(xs):.3f} [{lo:.3f}, {hi:.3f}]"
    print(f"\n{'arm':12s} {'AUC':22s} selection")
    for k in ARMS:
        print(f"{k:12s} {row(k, ts):22s} {row('sel:' + k, ts)}")

    def diff(a, b, xs_t):
        d = [per[t][a] - per[t][b] for t in xs_t]
        lo, hi = bootstrap(d)
        return st.mean(d), lo, hi
    print("\npaired differences in selection accuracy (mean, 95% CI):")
    for a, b in [("T", "F(E,J)"), ("F(T,F(E,J))", "T"), ("F(T,J)", "T"), ("T", "J")]:
        m, lo, hi = diff("sel:" + a, "sel:" + b, ts)
        print(f"  {a:12s} - {b:8s} {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    m1 = diff("sel:T", "sel:F(E,J)", ts)
    f1, f2 = diff("sel:F(T,F(E,J))", "sel:T", ts), diff("sel:F(T,J)", "sel:T", ts)
    print(f"\nRule 2 (fusion beats TestGRAD): {'PASS' if f1[1] > 0 or f2[1] > 0 else 'FAIL'}")
    reading = ("ObliGate dominated on Pro" if m1[1] > 0 and not (f1[1] > 0 or f2[1] > 0) else
               "TestGRAD no better on Pro" if m1[2] < 0.05 else "neither reading")
    print(f"Rule 3 reading: {reading}")
    print("\nper repository (selection):")
    for r_ in sorted({repo(t) for t in ts}):
        xs_t = [t for t in ts if repo(t) == r_]
        print(f"  {r_:12s} n={len(xs_t):2d} loss0 {sum(meta[t]['loss'] == 0 for t in xs_t):2d}", end="")
        for k in ARMS:
            print(f"  {k} {st.mean(per[t]['sel:' + k] for t in xs_t):.3f}", end="")
        print()


if __name__ == "__main__":
    main()
