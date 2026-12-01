"""v3 step S4 evaluation: disagreement-targeted probes (diff) vs regenerated v2 probes (generic) on Verified 92.
Plan: v3_dev/PLAN.md. No LLM.

Usage: python3 m4/s4_eval.py <v3_dev dir>
"""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from oracle import load_probes  # noqa: E402
from v3_eval import CONTESTED, X, arms, boot, rows_by_task, verdicts  # noqa: E402


def main():
    d = Path(sys.argv[1])
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(X / "m7_genreq_verified/judge.jsonl"))}
    per, stats = {}, {}
    for v in ("generic", "diff"):
        q = rows_by_task(d / f"oracle_{v}.jsonl", False)
        per[v], s = {}, {"probes": 0, "varying": 0, "base_exc": 0, "inf": 0, "help": 0, "harm": 0, "cov": 0, "missing": 0, "tailored": 0}
        for t in CONTESTED:
            pd = d / f"run_{v}" / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
                s["missing"] += 1
                per[v][t] = None
                continue
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
            S = sorted(rows); lab = {c: rows[c]["label"] for c in S}
            sel, n_inf, h, x = arms(S, rows, varying, ver, lab, {c: jd.get((t, c)) for c in S})
            per[v][t] = sel
            s["probes"] += len(base); s["varying"] += len(varying)
            s["base_exc"] += sum(b["out"].startswith("EXC") for b in base.values())
            for p in varying:  # varies only through a name error on some candidates: probe tailored to one patch
                outs = [rows[c]["obs"][p]["out"] for c in S if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})]
                s["tailored"] += any(re.match(r"EXC (AttributeError|ImportError|NameError|ModuleNotFoundError)", o) for o in outs)
            s["inf"] += n_inf; s["help"] += h; s["harm"] += x; s["cov"] += n_inf > 0
        stats[v] = s
    ts = [t for t in CONTESTED if per["generic"][t] and per["diff"][t]]
    print(f"tasks with both probe sets: {len(ts)} / {len(CONTESTED)}")
    for v in per:
        s = stats[v]
        m = {a: st.mean(per[v][t][a] for t in ts) for a in ("Random", "E", "F(E,J)", "Lex(E,J)")}
        print(f"{v:9s} probes {s['probes']}, varying {s['varying']} ({s['varying'] / max(s['probes'], 1):.1%}), "
              f"base raised {s['base_exc'] / max(s['probes'], 1):.0%}, informative verdicts {s['inf']} "
              f"(helpful {s['help']}, harmful {s['harm']}, {s['help'] / max(s['help'] + s['harm'], 1):.0%}), "
              f"tasks with evidence {s['cov']}, missing {s['missing']}, varying with name errors {s['tailored']}")
        print(f"          Random {m['Random']:.3f}  E {m['E']:.3f}  F(E,J) {m['F(E,J)']:.3f}  Lex(E,J) {m['Lex(E,J)']:.3f}")
    for arm in ("E", "F(E,J)", "Lex(E,J)"):
        mm, lo, hi = boot([per["diff"][t][arm] - per["generic"][t][arm] for t in ts])
        print(f"diff - generic, {arm:9s}: {mm:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    mm = st.mean(per["diff"][t]["E"] - per["generic"][t]["E"] for t in ts)
    cov = stats["diff"]["cov"]
    print(f"Keep rule (E mean > 0 AND tasks with evidence > 29): E {mm:+.3f}, evidence {cov} -> "
          f"{'PASS' if mm > 0 and cov > 29 else 'FAIL'}")


if __name__ == "__main__":
    main()
