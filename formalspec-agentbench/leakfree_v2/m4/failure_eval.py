"""Post-hoc failure analysis of the frozen M4 v2 runs, one definition for dev and test. No LLM or Docker.

Usage: python3 m4/failure_eval.py <m4 dir> > result.txt
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse, ranks  # noqa: E402
from eval import BALANCED, within_auc  # noqa: E402
from oracle import load_probes  # noqa: E402
from v2_eval import evidence  # noqa: E402


def pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    sx, sy = sum((a - mx) ** 2 for a in x), sum((b - my) ** 2 for b in y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) ** 0.5 if sx and sy else None


def repo(t):
    return next(r for r in ("ansible", "openlibrary", "qutebrowser") if r in t)


def task_row(run, t, orc, judge):
    pd = run / "tasks" / t / "probes"
    rej, _ = evidence(pd, orc.get(t, {}))
    _, rows, _, _ = load_probes(pd)
    bal = [c for c in BALANCED if c in rows]
    lab = {c: rows[c]["label"] for c in bal}
    E = {c: rej.get(c, 0) for c in bal}
    J = {c: judge.get((t, c), {}).get("p_correct") for c in bal}
    C, W = [c for c in bal if lab[c] == 1], [c for c in bal if lab[c] == 0]
    cj = [c for c in bal if J[c] is not None]
    rho = None
    if len(set(E[c] for c in cj)) > 1 and len(set(J[c] for c in cj)) > 1:
        re_, rj = ranks({c: E[c] for c in cj}), ranks({c: J[c] for c in cj})
        rho = pearson([re_[c] for c in cj], [rj[c] for c in cj])
    return {"repo": repo(t), "n": len(bal), "wrong": len(W), "tp": -sum(E[c] for c in W), "fp": -sum(E[c] for c in C),
            "w_hit": sum(E[c] < 0 for c in W), "c_hit": sum(E[c] < 0 for c in C), "n_c": len(C), "n_w": len(W),
            "rho": rho, "E": within_auc(E, lab, BALANCED), "J": within_auc(J, lab, BALANCED),
            "F": within_auc(fuse(E, J), lab, BALANCED), "evid": any(E[c] < 0 for c in bal)}


def report(name, rows):
    tp, fp = sum(r["tp"] for r in rows), sum(r["fp"] for r in rows)
    share = sum(r["wrong"] for r in rows) / sum(r["n"] for r in rows)
    wh, ch = sum(r["w_hit"] for r in rows) / sum(r["n_w"] for r in rows), sum(r["c_hit"] for r in rows) / sum(r["n_c"] for r in rows)
    rw, rc = tp / sum(r["n_w"] for r in rows), fp / sum(r["n_c"] for r in rows)
    rhos = [r["rho"] for r in rows if r["rho"] is not None]
    ev = [r for r in rows if r["evid"]]
    print(f"{name:16s} {len(rows):3d} {share:.3f} {tp + fp:5d} {tp / (tp + fp):.3f} {tp / (tp + fp) / share:.2f} "
          f"{wh:.3f} {ch:.3f} {rw:.2f} {rc:.2f} {st.mean(rhos):+.3f} {len(rhos):3d} {len(ev):3d} "
          f"{st.mean(r['F'] - r['J'] for r in ev):+.3f}")


def main():
    D = Path(sys.argv[1])
    print("POST HOC, not pre-registered")
    print("group            tasks share rej prec lift wrong_hit correct_hit rej/wrong rej/correct rho_EJ rho_n evid_tasks F-J_on_evid")
    for split, tasks, o, j in (("dev", "dev_tasks.json", "dev_oracle.jsonl", "dev_judge.jsonl"),
                               ("test", "test_done.json", "test_oracle.jsonl", "test_judge.jsonl")):
        orc = by_task(D / o)
        judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, (D / j).open())}
        rows = [task_row(D / "run", t, orc, judge) for t in json.loads((D / tasks).read_text())]
        report(f"{split} ALL", rows)
        for r in ("ansible", "openlibrary", "qutebrowser"):
            sub = [x for x in rows if x["repo"] == r]
            if len(sub) > 2:
                report(f"{split} {r}", sub)


if __name__ == "__main__":
    main()
