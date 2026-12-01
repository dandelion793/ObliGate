"""Dev-set evaluation of requirement-level failure adjudication (M4 v2 exploration; never run on test_tasks).

Arms (balanced pool, within-task AUC, task-level bootstrap):
  A4               ObliGate as pre-registered (o + 0.5 r)
  A8_adj_<v>       A4 with failures the adjudicator labels OVERSPECIFIED counted as passes (v = full | blind)
  A8_adj_<v>_lax   sensitivity: UNCLEAR failures excused too
  J                execution-free judge p_correct (m4/llm_judge.py)
  F(x, J)          within-task rank fusion (mean of average ranks; abstentions rank last)
Primary comparisons (declared in m4_decisive/DEV_ADJUDICATION.md before the adjudicator was run):
  A8_adj_full - A4,   F(A8_adj_full, J) - F(A4, J)   (the latter is the R2E-Gym-style hybrid baseline)

Usage: python3 m4/dev_adjudication_eval.py <run dir> <task list json> <judge jsonl> <adj full jsonl> <adj blind jsonl>
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from eval import FAIL, BALANCED, node_val, within_auc, bootstrap, best_of_k  # noqa: E402,F401


def load(path: str, key=lambda r: (r["instance_id"], r["cid"])) -> dict:
    p = Path(path)
    return {key(r): r for r in map(json.loads, p.open())} if p.exists() else {}


def match(verdicts: dict, node: str):
    if node in verdicts:
        return verdicts[node]
    tail = node.split("::")[-1]
    hits = [v for k, v in verdicts.items() if k.split("::")[-1] == tail]
    return hits[0] if len(hits) == 1 else None


def a4_score(row: dict, g: dict, excuse=lambda n: False):
    def val(n):
        v = node_val(row, n)
        return 1 if v == 0 and row["status"] == "OK" and excuse(n) else v

    def frac(ns):
        vs = [v for v in map(val, ns) if v is not None]
        return sum(vs) / len(vs) if vs else None
    ob, reg = g.get("fail_on_base", []), g.get("regression_tests", [])
    o, r = (frac(ob) if ob else None), (frac(reg) if reg else None)
    if o is None and r is None:
        return None
    return 0.5 * r if o is None else o + 0.5 * (r or 0.0)


def ranks(scores: dict) -> dict:
    lo = min([v for v in scores.values() if v is not None] or [0]) - 1
    vals = {c: lo if v is None else v for c, v in scores.items()}
    order = sorted(vals, key=vals.get)
    out, i = {}, 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        for c in order[i:j + 1]:
            out[c] = (i + j) / 2
        i = j + 1
    return out


def fuse(a: dict, b: dict) -> dict:
    ra, rb = ranks(a), ranks(b)
    return {c: (ra[c] + rb[c]) / 2 for c in a}


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    judge, adj = load(sys.argv[3]), {"full": load(sys.argv[4]), "blind": load(sys.argv[5])}
    per, stats = {}, {"failures": 0, "verdicts": {}, "missing_verdict": 0, "status_mismatch": 0}
    for t in tasks:
        td = run / "tasks" / t
        g = json.loads((td / "A4" / "repro.json").read_text())
        rows = {r["cid"]: r for r in map(json.loads, (td / "candidates.jsonl").open()) if r["cid"] in BALANCED}
        detail = load(td / "detail_dev.jsonl", key=lambda r: r["cid"]) if (td / "detail_dev.jsonl").exists() else {}
        labels = {c: r["label"] for c, r in rows.items()}
        arms = {"A4": {c: a4_score(r, g) for c, r in rows.items()},
                "J": {c: judge.get((t, c), {}).get("p_correct") for c in rows}}
        scored = g.get("fail_on_base", []) + g.get("regression_tests", [])
        for v in ("full", "blind"):
            for lax in (False, True):
                ok = {"OVERSPECIFIED", "UNCLEAR"} if lax else {"OVERSPECIFIED"}
                sc = {}
                for c, r in rows.items():
                    verd = adj[v].get((t, c), {}).get("verdicts", {})
                    sc[c] = a4_score(r, g, excuse=lambda n: match(verd, n) in ok)
                    if v == "full" and not lax:
                        for n in scored:
                            if r["status"] == "OK" and r["nodes"].get(n) in FAIL:
                                stats["failures"] += 1
                                m = match(verd, n)
                                stats["verdicts"][str(m)] = stats["verdicts"].get(str(m), 0) + 1
                                d = detail.get(c, {}).get("nodes", {}).get(n)
                                stats["status_mismatch"] += d is not None and d not in FAIL
                arms[f"A8_adj_{v}{'_lax' if lax else ''}"] = sc
        for k in [k for k in arms if k != "J"]:
            arms[f"F({k},J)"] = fuse(arms[k], arms["J"])
        per[t] = {k: within_auc(s, labels, BALANCED) for k, s in arms.items()}

    names = list(next(iter(per.values())))
    print(f"tasks={len(per)}  failures={stats['failures']}  verdicts={stats['verdicts']}  "
          f"rerun status mismatches={stats['status_mismatch']}")
    print(f"{'arm':28s} {'AUC':>6s}  95% CI")
    for k in names:
        xs = [per[t][k] for t in per]
        lo, hi = bootstrap(xs)
        print(f"{k:28s} {st.mean(xs):6.3f}  [{lo:.3f}, {hi:.3f}]")
    print("\npaired differences (mean, 95% CI):")
    for a, b in [("A8_adj_full", "A4"), ("A8_adj_blind", "A4"), ("A8_adj_full", "A8_adj_blind"),
                 ("F(A8_adj_full,J)", "F(A4,J)"), ("F(A8_adj_blind,J)", "F(A4,J)"), ("F(A8_adj_full,J)", "J"),
                 ("F(A4,J)", "A4")]:
        d = [per[t][a] - per[t][b] for t in per]
        lo, hi = bootstrap(d)
        print(f"  {a:20s} - {b:14s} {st.mean(d):+.3f}  [{lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    main()
