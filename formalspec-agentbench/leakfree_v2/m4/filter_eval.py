"""Evaluate invalid-probe filters on dev (plan: experiments/m4_probefilter/PLAN.md). No LLM calls.

Usage: python3 m4/filter_eval.py <m4 run dir> <task list json> <oracle jsonl> <judge jsonl> <trace dir>
"""
from __future__ import annotations

import json
import random
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from eval import BALANCED, arm_scores, bootstrap, within_auc  # noqa: E402
from oracle import load_probes  # noqa: E402
from oracle_eval import informative  # noqa: E402
from v2_eval import fused_select  # noqa: E402

STATIC = re.compile(r"getsource|__code__|co_names|__dataclass_|\bpatch\(|\bMock\(|MagicMock")
CALL_FAIL = re.compile(r"^EXC (ImportError|ModuleNotFoundError|AttributeError|NameError|TypeError)\b|"
                       r"ImportError|AttributeError|NameError|TypeError|not found|not_importable|missing")
TRACE_CAP = 400
ARMS = ("none", "S", "O", "R", "S+O", "S+O+R")


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    orc = by_task(sys.argv[3])
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    tdir = Path(sys.argv[5])
    per, tp, fp, drop, kept = {}, {}, {}, {a: 0 for a in ARMS}, {a: 0 for a in ARMS}
    same = diff = traced_tasks = capped = rows_seen = cap_drop = 0
    for t in tasks:
        varying, rows, base, src = load_probes(run / "tasks" / t / "probes")
        labels = {c: rows[c]["label"] for c in rows}
        trace = {}
        tf = tdir / f"{t}.jsonl"
        if tf.exists():
            trace = {r["cid"]: r for r in map(json.loads, tf.open())}
            traced_tasks += 1

        def reached(p):
            if not trace:
                return True  # no trace: the filter cannot apply
            for c, r in trace.items():
                ch = {f"{f}:{l}" for f, ls in r.get("changed", {}).items() for l in ls}
                if ch & set(r.get("obs", {}).get(p, {}).get("trace", [])):
                    return True
            return False
        rej = {a: {c: 0 for c in rows} for a in ARMS}
        for p in varying:
            obs = {c: r["obs"][p]["out"] for c, r in rows.items() if r["status"] == "OK" and p in r.get("obs", {})}
            for c, o in obs.items():
                if c in trace and p in trace[c].get("obs", {}):
                    same += trace[c]["obs"][p]["out"] == o; diff += trace[c]["obs"][p]["out"] != o
            b = base[p]["out"]
            if base[p]["tag"] == "PRESERVE" and b.startswith("RET "):
                v = {c: o == b for c, o in obs.items()}
            elif p in orc.get(t, {}):
                ok = set(orc[t][p]["checker_ok"])
                shown = {rows[c]["obs"][p]["out"] for c in BALANCED if c in rows and p in rows[c].get("obs", {})}
                v = {c: o in ok for c, o in obs.items() if o in shown}
            else:
                continue
            s_bad, r_bad = bool(STATIC.search(src.get(p, ""))), not reached(p)
            tl = [len(r.get("obs", {}).get(p, {}).get("trace", [])) for r in trace.values()]
            rows_seen += len(tl); capped += sum(n >= TRACE_CAP for n in tl)
            cap_drop += r_bad and any(n >= TRACE_CAP for n in tl)
            for a in ARMS:
                if ("S" in a and s_bad) or ("R" in a and r_bad):
                    drop[a] += 1
                    continue
                vv = {c: g for c, g in v.items() if not ("O" in a.split("+") and not g and CALL_FAIL.search(obs[c]))}
                if informative(vv):
                    kept[a] += 1
                    for c, g in vv.items():
                        rej[a][c] += not g
        bal = [c for c in BALANCED if c in rows]
        lab = {c: labels[c] for c in bal}
        for a in ARMS:
            tp[a, t] = sum(rej[a][c] for c in bal if lab[c] == 0)
            fp[a, t] = sum(rej[a][c] for c in bal if lab[c] == 1)
        crows = [r for r in map(json.loads, (run / "tasks" / t / "candidates.jsonl").open()) if r["cid"] in BALANCED]
        A4 = arm_scores(run / "tasks" / t, crows)["A4_obligate"]
        J = {c: judge.get((t, c), {}).get("p_correct") for c in bal}
        res = {"J": within_auc(J, lab, BALANCED), "F(A4,J)": within_auc(fuse(A4, J), lab, BALANCED)}
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in bal if lab[c] == 1], [c for c in bal if lab[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(120)]
        for a in ARMS:
            E = {c: -rej[a][c] for c in bal}
            res[a] = within_auc(E, lab, BALANCED)
            res[f"F({a})"] = within_auc(fuse(E, J), lab, BALANCED)
            res[f"sel:{a}"] = st.mean(fused_select(E, J, lab, S) for S in subs)
        per[t] = res
    print(f"tasks {len(tasks)}; traced {traced_tasks}; traced outputs equal to original {same}, different {diff}")
    prec = lambda a, ts: sum(tp[a, t] for t in ts) / max(sum(tp[a, t] + fp[a, t] for t in ts), 1)
    print(f"{'arm':7s} {'dropped':>7s} {'counted':>7s} {'rejects':>7s} {'prec':>6s} {'tasks':>5s} {'E AUC':>6s}  {'F AUC [CI]':24s} sel")
    for a in ARMS:
        xs = [per[t][f"F({a})"] for t in tasks]; lo, hi = bootstrap(xs)
        print(f"{a:7s} {drop[a]:7d} {kept[a]:7d} {sum(tp[a, t] + fp[a, t] for t in tasks):7d} {prec(a, tasks):6.3f} "
              f"{sum(tp[a, t] + fp[a, t] > 0 for t in tasks):5d} {st.mean(per[t][a] for t in tasks):6.3f}  "
              f"{st.mean(xs):.3f} [{lo:.3f}, {hi:.3f}]     {st.mean(per[t]['sel:' + a] for t in tasks):.3f}")
    print(f"J {st.mean(per[t]['J'] for t in tasks):.3f}; F(A4,J) {st.mean(per[t]['F(A4,J)'] for t in tasks):.3f}")
    print("\nRejections each filter removes (removed = none minus arm):")
    for a in ARMS[1:]:
        rt, rf = sum(tp["none", t] - tp[a, t] for t in tasks), sum(fp["none", t] - fp[a, t] for t in tasks)
        print(f"  {a:7s} removed {rt + rf:4d}  of which on wrong patches {rt:4d}  precision {rt / max(rt + rf, 1):.3f}")
    print(f"trace rows at cap {capped} of {rows_seen}; probes dropped by R only because a capped trace missed: {cap_drop}")
    print("\nGate E:")
    rng = random.Random(0)
    d = sorted(prec("S+O+R", s) - prec("none", s) for s in ([rng.choice(tasks) for _ in tasks] for _ in range(10000)))
    print(f"  E1 precision S+O+R - none {prec('S+O+R', tasks) - prec('none', tasks):+.3f} [{d[250]:+.3f}, {d[9750]:+.3f}]  {'PASS' if d[250] > 0 else 'FAIL'}")
    x = [per[t]["F(S+O+R)"] - per[t]["F(none)"] for t in tasks]; lo, hi = bootstrap(x)
    print(f"  E2 F(S+O+R) - F(none) {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]  {'PASS' if st.mean(x) >= -0.01 else 'FAIL'}")


if __name__ == "__main__":
    main()
