"""Evaluate contract checking against the checker on the same probes (plan: experiments/m4_contract/PLAN.md).

Usage: python3 m4/contract_eval.py <m4 run dir> <task list json> <compiled jsonl> <oracle jsonl> <judge jsonl>
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from eval import BALANCED, arm_scores, within_auc, bootstrap  # noqa: E402
from oracle import load_probes  # noqa: E402
from oracle_eval import verdicts, informative  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import fused_select, select  # noqa: E402


def by_task(path: str) -> dict:
    q: dict = {}
    for r in map(json.loads, Path(path).open()):
        q.setdefault(r["instance_id"], {})[r["probe"]] = r
    return q


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    comp, orc = by_task(sys.argv[3]), by_task(sys.argv[4])
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[5]).open())}
    SRC = ("contract", "forced", "checker", "preservation")
    per, tp, fp, answered, queried = {}, {}, {}, {}, 0
    for t in tasks:
        varying, rows, base, _ = load_probes(run / "tasks" / t / "probes")
        labels = {c: rows[c]["label"] for c in rows}
        rej = {s: {c: 0 for c in rows} for s in SRC}
        for p in varying:
            obs = {c: r["obs"][p]["out"] for c, r in rows.items() if r["status"] == "OK" and p in r.get("obs", {})}
            b = base[p]["out"]
            vs = {}
            if base[p]["tag"] == "PRESERVE" and b.startswith("RET "):
                vs["preservation"] = {c: o == b for c, o in obs.items()}
            else:
                queried += 1
                if p in comp.get(t, {}):
                    vs["contract"], vs["forced"] = verdicts(comp[t][p], rows)
                    answered[t] = answered.get(t, 0) + bool(vs["contract"])
                if p in orc.get(t, {}):
                    ok = set(orc[t][p]["checker_ok"])
                    shown = {rows[c]["obs"][p]["out"] for c in BALANCED if c in rows and p in rows[c].get("obs", {})}
                    vs["checker"] = {c: o in ok for c, o in obs.items() if o in shown}
            for s, v in vs.items():
                if informative(v):
                    for c, good in v.items():
                        rej[s][c] += not good
        bal = [c for c in BALANCED if c in rows]
        for s in SRC:
            tp[s, t] = sum(rej[s][c] for c in bal if labels[c] == 0)
            fp[s, t] = sum(rej[s][c] for c in bal if labels[c] == 1)
        lab = {c: labels[c] for c in bal}
        crows = [r for r in map(json.loads, (run / "tasks" / t / "candidates.jsonl").open()) if r["cid"] in BALANCED]
        sc = arm_scores(run / "tasks" / t, crows)
        J = {c: judge.get((t, c), {}).get("p_correct") for c in bal}
        A4 = {c: sc["A4_obligate"].get(c) for c in bal}
        E = {s: {c: -(rej[s][c] + (0 if s == "preservation" else rej["preservation"][c])) for c in bal} for s in SRC}
        arms = {"A4": A4, "J": J, "E_contract": E["contract"], "E_forced": E["forced"], "E_checker": E["checker"]}
        fus = {"F(A4,J)": ("A4", "J"), "F(Ec,J)": ("E_contract", "J"), "F(Ef,J)": ("E_forced", "J"), "F(Echk,J)": ("E_checker", "J")}
        res = {k: within_auc(s, lab, BALANCED) for k, s in arms.items()}
        res.update({k: within_auc(fuse(arms[a], arms[b]), lab, BALANCED) for k, (a, b) in fus.items()})
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in bal if lab[c] == 1], [c for c in bal if lab[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(120)]
        res["sel:J"] = st.mean(select(J, lab, S) for S in subs)
        for k, (a, b) in fus.items():
            res["sel:" + k] = st.mean(fused_select(arms[a], arms[b], lab, S) for S in subs)
        per[t] = res
    repo = lambda t: t.split("__")[1].split("-")[0]
    prec = lambda s, ts: sum(tp[s, t] for t in ts) / max(sum(tp[s, t] + fp[s, t] for t in ts), 1)
    groups = {"ALL": tasks, **{r: [t for t in tasks if repo(t) == r] for r in sorted({repo(t) for t in tasks})}}
    shares = {}
    for g, ts in groups.items():
        w = c = 0
        for t in ts:
            for l in (run / "tasks" / t / "candidates.jsonl").open():
                r = json.loads(l)
                if r["cid"] in BALANCED:
                    w += r["label"] == 0; c += r["label"] == 1
        shares[g] = w / (w + c)
    print(f"tasks {len(tasks)}; probes queried {queried}; answered by contract {sum(answered.values())}")
    print(f"{'group':14s} {'incorrect share':>15s}  " + "  ".join(f"{s:>22s}" for s in SRC))
    for g, ts in groups.items():
        cells = [f"{prec(s, ts):.3f} n={sum(tp[s, t] + fp[s, t] for t in ts):5d} tasks={sum(tp[s, t] + fp[s, t] > 0 for t in ts):2d}" for s in SRC]
        print(f"{g:14s} {shares[g]:15.3f}  " + "  ".join(f"{c:>22s}" for c in cells))
    rng = random.Random(0)
    d = []
    for _ in range(10000):
        s = [rng.choice(tasks) for _ in tasks]
        d.append(prec("contract", s) - prec("checker", s))
    d.sort()
    print(f"\nprecision contract - checker {prec('contract', tasks) - prec('checker', tasks):+.3f} [{d[250]:+.3f}, {d[9750]:+.3f}]")
    chk_tasks = [t for t in tasks if tp["checker", t] + fp["checker", t] > 0]
    cov = sum(tp["contract", t] + fp["contract", t] > 0 for t in chk_tasks)
    print(f"contract rejection on {cov}/{len(chk_tasks)} tasks with checker evidence = {cov / max(len(chk_tasks), 1):.0%}")
    print(f"\n{'arm':12s} {'AUC':22s} selection")
    for k in ("A4", "J", "E_contract", "E_forced", "E_checker", "F(A4,J)", "F(Ec,J)", "F(Ef,J)", "F(Echk,J)"):
        xs = [per[t][k] for t in tasks]; lo, hi = bootstrap(xs)
        sel = per[tasks[0]].get("sel:" + k)
        extra = ""
        if sel is not None:
            ys = [per[t]["sel:" + k] for t in tasks]; a, b = bootstrap(ys)
            extra = f"{st.mean(ys):.3f} [{a:.3f}, {b:.3f}]"
        print(f"{k:12s} {st.mean(xs):.3f} [{lo:.3f}, {hi:.3f}]   {extra}")
    print("\npaired differences:")
    for a, b in (("F(Ec,J)", "F(Echk,J)"), ("F(Ec,J)", "F(A4,J)"), ("F(Ec,J)", "J"), ("E_contract", "E_checker"), ("E_contract", "E_forced")):
        x = [per[t][a] - per[t][b] for t in tasks]; lo, hi = bootstrap(x)
        print(f"  {a:12s} - {b:12s} {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    print("\nper repository AUC:")
    for r_, ts in groups.items():
        print(f"  {r_:14s} n={len(ts):2d}  " + "  ".join(f"{k} {st.mean(per[t][k] for t in ts):.3f}" for k in ("J", "F(A4,J)", "F(Echk,J)", "F(Ec,J)")))


if __name__ == "__main__":
    main()
