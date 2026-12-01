"""Direction 3: evidence-gated selection, offline on development data only (no LLM, no Docker).

Datasets (all used / development): DV = Verified 92 (generic + S4 probes, M7 judge); DP = Pro test 80 (M4 + S4 probes,
official requirements, test judge; 1+3 subsets). Fresh v3_frozen tasks are NOT read.
Rules are fixed in code before running; the learned gate is evaluated leave-one-dataset-out only.
Usage: python3 m4/gating_offline.py
"""
from __future__ import annotations

import json
import math
import random
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from dev_adjudication_eval import fuse  # noqa: E402
from redesign_offline import lex  # noqa: E402
from v2_eval import N_SUBSETS, select  # noqa: E402
from v3_eval import CONTESTED, X, boot, rows_by_task, score, verdicts  # noqa: E402

V = X / "v3_dev"
EXPECT = re.compile(r"expected (output|result|behaviou?r)|should (return|be|raise|give|produce|output)|instead of|"
                    r"rather than|actual (output|result)|```", re.I)


def load(name):
    if name == "DV":
        sets = [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")]
        tasks, judge, pro = CONTESTED, X / "m7_genreq_verified/judge.jsonl", False
        import verified_task as vt
        text = lambda t: vt._rows()[t]["problem_statement"]
    else:
        sets = [(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")]
        tasks, judge, pro = json.load(open(X / "m4_decisive/test_done.json")), X / "m4_decisive/test_judge.jsonl", True
        text = lambda t: "official requirements"  # Pro always has explicit requirements + interface
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    qs = [(r, rows_by_task(o, False)) for r, o in sets]
    out = {}
    for t in tasks:
        E, n_inf, n_var, rows = None, 0, 0, None
        for run, q in qs:
            varying, rows_, base, ver = verdicts(run / "tasks" / t / "probes", q.get(t, {}), 0)
            rows = rows or rows_
            S = sorted(c for c in rows_ if not pro or (c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8))
            lab = {c: rows_[c]["label"] for c in S}
            e, _, ni, _, _ = score(S, rows_, varying, ver, lab)
            E = e if E is None else {c: E[c] + e.get(c, 0) for c in E}
            n_inf += ni; n_var += len(varying)
        S = sorted(E); lab = {c: rows[c]["label"] for c in S}
        J = {c: (jd.get((t, c)) if jd.get((t, c)) is not None else 0.5) for c in S}
        out[t] = {"S": S, "lab": lab, "E": E, "J": J, "n_inf": n_inf, "n_var": n_var,
                  "explicit": True if pro else bool(EXPECT.search(text(t))), "pro": pro}
    return out


def rank01(d):
    """Within-task rank normalised to [0,1], ties averaged; higher = better."""
    vals = sorted(d.values()); n = len(vals)
    return {c: (sum(v < x for v in vals) + 0.5 * (sum(v == x for v in vals) - 1)) / max(n - 1, 1) for c, x in d.items()}


def feats(r, c, S):
    E, J = {k: r["E"][k] for k in S}, {k: r["J"][k] for k in S}
    rE, rJ = rank01(E), rank01(J)
    sepE = float(len(set(E.values())) > 1)
    spreadJ = max(J.values()) - min(J.values())
    return [1.0, rE[c], rJ[c], rE[c] * sepE, rJ[c] * float(r["explicit"]), rJ[c] * spreadJ, rJ[c] * (1 - sepE)]


def fit(X_, y, l2=1.0, it=400, lr=0.5):
    w = [0.0] * len(X_[0])
    for _ in range(it):
        g = [l2 * wi / len(X_) for wi in w]; g[0] = 0
        for x, t in zip(X_, y):
            p = 1 / (1 + math.exp(-sum(a * b for a, b in zip(w, x))))
            for i, xi in enumerate(x):
                g[i] += (p - t) * xi / len(X_)
        w = [wi - lr * gi for wi, gi in zip(w, g)]
    return w


def arms(r, S, w=None):
    E, J, lab = {c: r["E"][c] for c in S}, {c: r["J"][c] for c in S}, r["lab"]
    sepE = len(set(E.values())) > 1
    spreadJ = max(J.values()) - min(J.values())
    a = {"Random": st.mean(lab[c] for c in S), "J": select(J, lab, S), "E": select(E, lab, S),
         "F(E,J)": select(fuse(E, J), lab, S), "Lex(E,J)": select(lex(E, J), lab, S)}
    # G1 explicit-spec gate: fuse J only when the request states expected behaviour; else E first, J breaks ties
    a["G1 explicit"] = a["F(E,J)"] if r["explicit"] else a["Lex(E,J)"]
    # G2 confidence gate: J fused only when the review separates candidates strongly (spread >= 0.5)
    a["G2 J-confident"] = a["F(E,J)"] if spreadJ >= 0.5 else a["Lex(E,J)"]
    # G3 evidence-strength gate: with >= 2 informative verdicts trust E (Lex); otherwise fuse
    a["G3 E-strong"] = a["Lex(E,J)"] if r["n_inf"] >= 2 else a["F(E,J)"]
    if w is not None:
        sc = {c: sum(p * q for p, q in zip(w, feats(r, c, S))) for c in S}
        a["Learned (LODO)"] = select(sc, lab, S)
    return a


def evaluate(data, w=None):
    per = {}
    for t, r in data.items():
        if r["pro"]:
            C = sorted(c for c in r["S"] if r["lab"][c]); W = sorted(c for c in r["S"] if not r["lab"][c])
            if not C or not W:
                continue
            rng = random.Random(f"{t}-v2")
            subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
            rs = [arms(r, s, w) for s in subs]
            per[t] = {k: st.mean(x[k] for x in rs) for k in rs[0]}
        else:
            per[t] = arms(r, r["S"], w)
    return per


def train_rows(data):
    Xs, ys = [], []
    for r in data.values():
        if len(set(r["lab"].values())) < 2:
            continue
        for c in r["S"]:
            Xs.append(feats(r, c, r["S"])); ys.append(r["lab"][c])
    return Xs, ys


def main():
    D = {k: load(k) for k in ("DV", "DP")}
    for test, train in (("DV", "DP"), ("DP", "DV")):
        w = fit(*train_rows(D[train]))
        per = evaluate(D[test], w)
        ts = list(per)
        print(f"\n== {test} (tasks {len(ts)}; learned gate trained on {train}: w={[round(x, 2) for x in w]})")
        print(f"   explicit-spec tasks {sum(D[test][t]['explicit'] for t in ts)}, E separates on "
              f"{sum(len(set(D[test][t]['E'].values())) > 1 for t in ts)}")
        for a in per[ts[0]]:
            m, lo, hi = boot([per[t][a] - per[t]["F(E,J)"] for t in ts])
            print(f"   {a:15s} {st.mean(per[t][a] for t in ts):.3f}   vs F(E,J) {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    main()
