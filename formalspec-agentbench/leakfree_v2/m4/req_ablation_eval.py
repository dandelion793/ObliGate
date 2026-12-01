"""Supplementary 1 evaluation (plan: obligate_experiments/PLAN_req_ablation.md). No LLM.
Usage: python3 m4/req_ablation_eval.py <obligate_experiments dir>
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
from v3_eval import X, boot, rows_by_task, score, verdicts  # noqa: E402


def main():
    O = Path(sys.argv[1]); R = O / "req_ablation"
    tasks = json.load(open(O / "samples/req_ablation25.json"))
    cond = {"P1": (X / "m4_decisive/test_oracle.jsonl", X / "m4_decisive/test_judge.jsonl"),
            "P2": (R / "oracle_P2.jsonl", R / "judge_P2.jsonl"), "P3": (R / "oracle_P3.jsonl", R / "judge_P3.jsonl")}
    per, stats = {}, {}
    for k, (oj, jf) in cond.items():
        q = rows_by_task(oj, False)
        jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(jf))}
        per[k], s = {}, {"sep": 0, "help": 0, "harm": 0, "rej_c": 0, "judged_c": 0, "parsed_J": 0, "n_J": 0}
        for t in tasks:
            pd = R / "run" / "tasks" / t / "probes"
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
            bal = sorted(c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8)
            lab = {c: rows[c]["label"] for c in bal}
            E, _, n_inf, h, x = score(bal, rows, varying, ver, lab)
            sep = 0
            for p in ver:
                o = {c: rows[c]["obs"][p]["out"] for c in bal if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                good = {c: y in ver[p][0] for c, y in o.items()}
                if len(set(good.values())) < 2:
                    continue
                sep += 1
                C = [c for c in good if lab[c]]; s["judged_c"] += len(C); s["rej_c"] += sum(not good[c] for c in C)
            s["sep"] += sep; s["help"] += h; s["harm"] += x
            J = {}
            for c in bal:
                v = jd.get((t, c)); s["n_J"] += 1; s["parsed_J"] += v is not None
                J[c] = v if v is not None else 0.5
            Cc = [c for c in bal if lab[c]]; W = [c for c in bal if not lab[c]]
            rng = random.Random(f"{t}-v2")
            subs = [sorted([rng.choice(Cc)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
            rs = [{"J": select({c: J[c] for c in S}, lab, S), "E": select({c: E[c] for c in S}, lab, S),
                   "F(E,J)": select(fuse({c: E[c] for c in S}, {c: J[c] for c in S}), lab, S)} for S in subs]
            per[k][t] = {a: st.mean(r[a] for r in rs) for a in rs[0]} | {"sep": sep}
        stats[k] = s
    print(f"tasks {len(tasks)} (Pro test, 1+3 subsets; base rate 0.25)")
    for k in per:
        s = stats[k]; m = {a: st.mean(per[k][t][a] for t in tasks) for a in ("J", "E", "F(E,J)")}
        print(f"{k}: separating verdicts {s['sep']} ({s['sep'] / len(tasks):.2f}/task), helpful {s['help']} harmful {s['harm']} "
              f"({s['help'] / max(s['help'] + s['harm'], 1):.0%}), false-rejection share {s['rej_c'] / max(s['judged_c'], 1):.3f}, "
              f"J parsed {s['parsed_J']}/{s['n_J']} | J {m['J']:.3f}  E {m['E']:.3f}  F(E,J) {m['F(E,J)']:.3f}")
    for a, b in (("P2", "P1"), ("P3", "P1"), ("P3", "P2")):
        for arm in ("J", "E", "F(E,J)", "sep"):
            mm, lo, hi = boot([per[a][t][arm] - per[b][t][arm] for t in tasks])
            print(f"  {a}-{b} {arm:7s} {mm:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    d = [per["P2"][t]["F(E,J)"] - per["P1"][t]["F(E,J)"] for t in tasks]
    mm, lo, hi = boot(d)
    sJ = st.mean(per["P2"][t]["J"] - per["P1"][t]["J"] for t in tasks)
    hs = lambda k: stats[k]["help"] / max(stats[k]["help"] + stats[k]["harm"], 1)
    support = mm < 0 and hi < 0 and (sJ < 0 or hs("P2") < hs("P1"))
    narrow = lo <= 0 <= hi and abs(mm) < 0.03
    print(f"Interpretation rule: {'SUPPORT (requirement information drives judgement)' if support else ('NARROW the claim (cross-benchmark association)' if narrow else 'neither (report as inconclusive)')}")


if __name__ == "__main__":
    main()
