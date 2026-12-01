"""v3 step S4 on Pro: disagreement-targeted probes vs M4 v2 probes (plan: v3_dev/PLAN.md). No LLM.

Scoring as D-P in v3_eval.py: balanced pool c0-7/w0-7, 120 seeded 1-correct+3-incorrect subsets per task.
Usage: python3 m4/s4_pro_eval.py <v3_dev dir>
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
from v2_eval import N_SUBSETS  # noqa: E402
from v3_eval import X, arms, boot, rows_by_task, verdicts  # noqa: E402

NAME_ERR = re.compile(r"EXC (AttributeError|ImportError|NameError|ModuleNotFoundError)")


def main():
    d = Path(sys.argv[1])
    tasks = json.load(open(X / "m4_decisive/test_done.json"))
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(X / "m4_decisive/test_judge.jsonl"))}
    src = {"control": (X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"),
           "diff": (d / "run_diff_pro", d / "oracle_diff_pro.jsonl")}
    per, stats = {}, {}
    for v, (run, oj) in src.items():
        q = rows_by_task(oj, False)
        per[v], s = {}, dict.fromkeys(("probes", "varying", "base_exc", "inf", "help", "harm", "cov", "missing", "tailored"), 0)
        for t in tasks:
            pd = run / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
                s["missing"] += 1; continue
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
            bal = [c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8]
            lab = {c: rows[c]["label"] for c in bal}
            C = sorted(c for c in bal if lab[c]); W = sorted(c for c in bal if not lab[c])
            if not C or not W:
                s["missing"] += 1; continue
            _, n_inf, h, x = arms(sorted(bal), rows, varying, ver, lab, {})
            rng = random.Random(f"{t}-v2")
            subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
            J = {c: jd.get((t, c)) for c in bal}
            rs = [arms(S, rows, varying, ver, lab, J)[0] for S in subs]
            per[v][t] = {k: st.mean(r[k] for r in rs) for k in rs[0]}
            s["probes"] += len(base); s["varying"] += len(varying)
            s["base_exc"] += sum(b["out"].startswith("EXC") for b in base.values())
            s["tailored"] += sum(any(NAME_ERR.match(rows[c]["obs"][p]["out"]) for c in bal
                                     if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})) for p in varying)
            s["inf"] += n_inf; s["help"] += h; s["harm"] += x; s["cov"] += n_inf > 0
        stats[v] = s
    ts = [t for t in tasks if t in per["control"] and t in per["diff"]]
    print(f"tasks with both probe sets: {len(ts)} / {len(tasks)}")
    for v in per:
        s = stats[v]
        m = {a: st.mean(per[v][t][a] for t in ts) for a in ("Random", "E", "F(E,J)", "Lex(E,J)")}
        print(f"{v:8s} probes {s['probes']}, varying {s['varying']} ({s['varying'] / max(s['probes'], 1):.1%}), "
              f"base raised {s['base_exc'] / max(s['probes'], 1):.0%}, informative verdicts {s['inf']} "
              f"(helpful {s['help']}, harmful {s['harm']}, {s['help'] / max(s['help'] + s['harm'], 1):.0%}), "
              f"tasks with evidence {s['cov']}, missing {s['missing']}, varying with name errors {s['tailored']}")
        print(f"         Random {m['Random']:.3f}  E {m['E']:.3f}  F(E,J) {m['F(E,J)']:.3f}  Lex(E,J) {m['Lex(E,J)']:.3f}")
    for arm in ("E", "F(E,J)", "Lex(E,J)"):
        mm, lo, hi = boot([per["diff"][t][arm] - per["control"][t][arm] for t in ts])
        print(f"diff - control, {arm:9s}: {mm:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    mm = st.mean(per["diff"][t]["E"] - per["control"][t]["E"] for t in ts)
    c0, c1 = stats["control"]["cov"], stats["diff"]["cov"]
    print(f"Keep rule (E mean > 0 AND evidence tasks > control's {c0}): E {mm:+.3f}, evidence {c1} -> "
          f"{'PASS' if mm > 0 and c1 > c0 else 'FAIL'}")


if __name__ == "__main__":
    main()
