"""Stage B gate (METHOD_V2.md): rejection precision of probe evidence, by source, on the balanced pool.

Sources: requirement (blind, 3 samples, unanimous = trusted), req_forced (ablation: majority of determined samples,
no agreement requirement), preservation (y* = base observation), checker (sees outputs, must answer).
Also: within-task AUC of candidate scores built from evidence, alone and fused with the judge J.

Usage: python3 m4/oracle_eval.py <run dir> <task list json> <oracle jsonl> <judge jsonl>
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from eval import BALANCED, HARD, within_auc, best_of_k, bootstrap  # noqa: E402
from oracle import compile_expect, parse_obs, load_probes  # noqa: E402
from dev_adjudication_eval import a4_score, fuse  # noqa: E402


def sample_fn(s: dict):
    if not s.get("determined") or not s.get("expect"):
        return None
    return compile_expect(s["expect"])


def truth(fn, out: str) -> bool:
    v, exc = parse_obs(out)
    try:
        return fn(v, exc)
    except Exception:  # the expression does not fit this observation
        return False


def verdicts(row: dict, rows: dict) -> tuple[dict, dict]:
    """(trusted, forced): candidate -> True/False; absent = abstain."""
    fns = [sample_fn(s) for s in row["samples"]]
    trusted, forced = {}, {}
    for c, r in rows.items():
        o = r.get("obs", {}).get(row["probe"], {}).get("out") if r["status"] == "OK" else None
        if o is None:
            continue
        ts = [truth(f, o) for f in fns if f is not None]
        if len(ts) == len(fns) and len(set(ts)) == 1:
            trusted[c] = ts[0]
        if ts and sum(ts) * 2 != len(ts):
            forced[c] = sum(ts) * 2 > len(ts)
    return trusted, forced


def informative(v: dict) -> bool:
    pool = [v[c] for c in BALANCED if c in v]
    return True in pool and False in pool


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    q = {}
    for r in map(json.loads, Path(sys.argv[3]).open()):
        q.setdefault(r["instance_id"], {})[r["probe"]] = r
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    SRC = ("requirement", "req_forced", "preservation", "checker")
    tot = {s: {"queried": 0, "answered": 0, "informative": 0, "tp": 0, "fp": 0} for s in SRC}
    per_prec = {s: [] for s in SRC}
    covered = {s: 0 for s in SRC}
    per = {}
    for t in tasks:
        pd = run / "tasks" / t / "probes"
        varying, rows, base, _ = load_probes(pd)
        labels = {c: r["label"] for c, r in rows.items()}
        rej = {s: {c: 0 for c in rows} for s in SRC}
        for p in varying:
            per_src = {}
            b = base[p]["out"]
            if base[p]["tag"] == "PRESERVE" and b.startswith("RET "):
                per_src["preservation"] = {c: r["obs"][p]["out"] == b for c, r in rows.items()
                                           if r["status"] == "OK" and p in r.get("obs", {})}
            elif p in q.get(t, {}):
                row = q[t][p]
                per_src["requirement"], per_src["req_forced"] = verdicts(row, rows)
                ok = set(row["checker_ok"])
                shown = {rows[c]["obs"][p]["out"] for c in BALANCED if c in rows and p in rows[c].get("obs", {})}
                per_src["checker"] = {c: r["obs"][p]["out"] in ok for c, r in rows.items()
                                      if r["status"] == "OK" and r.get("obs", {}).get(p, {}).get("out") in shown}
            for s, v in per_src.items():
                tot[s]["queried"] += 1
                tot[s]["answered"] += bool(v)
                if informative(v):
                    tot[s]["informative"] += 1
                    for c, ok in v.items():
                        if not ok:
                            rej[s][c] += 1
                            if c in BALANCED:
                                tot[s]["tp" if labels[c] == 0 else "fp"] += 1
        for s in SRC:
            n_tp = sum(rej[s][c] for c in BALANCED if c in rows and labels[c] == 0)
            n_fp = sum(rej[s][c] for c in BALANCED if c in rows and labels[c] == 1)
            if n_tp + n_fp:
                per_prec[s].append(n_tp / (n_tp + n_fp)); covered[s] += 1
        pool = {c: labels[c] for c in rows}
        g = json.loads((run / "tasks" / t / "A4" / "repro.json").read_text())
        orig = {r["cid"]: r for r in map(json.loads, (run / "tasks" / t / "candidates.jsonl").open())}
        a4 = {c: a4_score(orig[c], g) for c in rows if c in orig}
        J = {c: judge.get((t, c), {}).get("p_correct") for c in rows}
        E = {c: -(rej["requirement"][c] + rej["preservation"][c]) for c in rows}
        CK = {c: -(rej["checker"][c] + rej["preservation"][c]) for c in rows}
        FE = {c: -(rej["req_forced"][c] + rej["preservation"][c]) for c in rows}
        arms = {"A4": a4, "J": J, "E_req+pres": E, "E_forced+pres": FE, "E_checker+pres": CK}
        bal = {k: {c: s.get(c) for c in BALANCED if c in rows} for k, s in arms.items()}
        for k in ("A4", "E_req+pres", "E_forced+pres", "E_checker+pres"):
            bal[f"F({k},J)"] = fuse(bal[k], bal["J"])
        per[t] = {k: within_auc(s, pool, BALANCED) for k, s in bal.items()}
        per[t].update({f"b4:{k}": best_of_k(arms[k], pool, HARD) for k in ("A4", "E_req+pres", "E_checker+pres")})
    print(f"{'source':14s} {'queried':>7s} {'answer':>7s} {'informative':>11s} {'rejections':>10s} {'pooled prec':>11s} "
          f"{'task prec':>9s} {'task cov':>8s}")
    for s in SRC:
        d = tot[s]; n = d["tp"] + d["fp"]
        print(f"{s:14s} {d['queried']:7d} {d['answered'] / max(d['queried'], 1):7.0%} {d['informative']:11d} {n:10d} "
              f"{d['tp'] / max(n, 1):11.3f} {st.mean(per_prec[s]) if per_prec[s] else 0:9.3f} "
              f"{covered[s]}/{len(tasks)}")
    print(f"\n{'arm':26s} {'mean':>6s}  95% CI")
    for k in next(iter(per.values())):
        xs = [per[t][k] for t in per]; lo, hi = bootstrap(xs)
        print(f"{k:26s} {st.mean(xs):6.3f}  [{lo:.3f}, {hi:.3f}]")
    print("\npaired differences:")
    for a, b in [("F(E_req+pres,J)", "F(A4,J)"), ("F(E_req+pres,J)", "F(E_checker+pres,J)"),
                 ("E_req+pres", "E_checker+pres"), ("E_req+pres", "E_forced+pres"), ("F(E_req+pres,J)", "J")]:
        d = [per[t][a] - per[t][b] for t in per]; lo, hi = bootstrap(d)
        print(f"  {a:20s} - {b:22s} {st.mean(d):+.3f}  [{lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    main()
