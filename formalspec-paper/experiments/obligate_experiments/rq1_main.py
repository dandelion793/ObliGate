"""RQ1 main table: the same six selectors on all four candidate collections, one code path (no LLM).
Pro (80, development) and Verified dev (92, development) are recomputed here; Verified fresh (68) and DeepSWE (33) are
recomputed with the same code and must reproduce their frozen evaluations (checked against the frozen result files).
Usage: python3 m4/rq1_main.py -> obligate_experiments/results/rq1_main.{txt,json}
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
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import N_SUBSETS, select  # noqa: E402
from v3_eval import CONTESTED, X, boot, rows_by_task, score, verdicts  # noqa: E402

R = X / "obligate_experiments/results"
ARMS = ("Random", "J", "E_generic", "F(E_generic,J)", "E_union", "F(E_union,J)")
COLL = [
    ("Pro", "development", True, json.load(open(X / "m4_decisive/test_done.json")),
     (X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (X / "v3_dev/run_diff_pro", X / "v3_dev/oracle_diff_pro.jsonl"),
     X / "m4_decisive/test_judge.jsonl"),
    ("Verified dev", "development", False, CONTESTED,
     (X / "v3_dev/run_generic", X / "v3_dev/oracle_generic.jsonl"), (X / "v3_dev/run_diff", X / "v3_dev/oracle_diff.jsonl"),
     X / "m7_genreq_verified/judge.jsonl"),
    ("Verified fresh", "independent", False, json.load(open(X / "v3_frozen/fresh_tasks.json")),
     (X / "v3_frozen/pooled68/run_generic", X / "v3_frozen/pooled68/oracle_generic.jsonl"),
     (X / "v3_frozen/pooled68/run_diff", X / "v3_frozen/pooled68/oracle_diff.jsonl"), X / "v3_frozen/pooled68/judge.jsonl"),
    ("DeepSWE", "independent", True, json.load(open(X / "v3_deepswe/run_generic/tasks.json")),
     (X / "v3_deepswe/run_generic", X / "v3_deepswe/oracle_generic.jsonl"), (X / "v3_deepswe/run_diff", X / "v3_deepswe/oracle_diff.jsonl"),
     X / "v3_deepswe/judge.jsonl"),
]
TESTGRAD = {"Pro": ("m6_testgrad_pro/result.txt", r"^T\s+[0-9.]+ \[[^]]+\]\s+([0-9.]+)", 80),
            "Verified dev": ("m6_testgrad_pro/verified_result.txt", r"^T\s+contested acc ([0-9.]+)", 92),
            "Verified fresh": ("v3_frozen/pooled68_result_v2.txt", r"TestGRAD\s+([0-9.]+)\s+\(on (\d+) tasks", None)}
FROZEN = {"Verified fresh": "v3_frozen/pooled68_result_v2.txt", "DeepSWE": "v3_deepswe/result.txt"}


def per_task(balanced, tasks, gen, diff, judge):
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    q = {"generic": rows_by_task(gen[1], False), "diff": rows_by_task(diff[1], False)}
    runs = {"generic": gen[0], "diff": diff[0]}
    per, cov, k = {}, {"generic": 0, "union": 0}, {}
    fun = {v: dict.fromkeys(("probes", "base_raised", "varying", "informative", "helpful", "harmful", "tasks_inf"), 0) for v in runs}
    for t in tasks:
        Es, ninf, rows0 = {}, {}, None
        for v in ("generic", "diff"):
            pd = runs[v] / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
                break
            varying, rows, base, ver = verdicts(pd, q[v].get(t, {}), 0)
            rows0 = rows0 or rows
            pool = sorted(c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8) if balanced else sorted(rows)
            lab = {c: rows[c]["label"] for c in pool}
            Es[v], _, ninf[v], h_, x_ = score(pool, rows, varying, ver, lab)
            if lab and 0 < sum(lab.values()) < len(lab):
                f = fun[v]; f["probes"] += len(base); f["varying"] += len(varying); f["informative"] += ninf[v]
                f["base_raised"] += sum(str(b_["out"]).startswith("EXC") for b_ in base.values())
                f["helpful"] += h_; f["harmful"] += x_; f["tasks_inf"] += ninf[v] > 0
        else:
            pool = sorted(Es["generic"]); lab = {c: rows0[c]["label"] for c in pool}
            C = [c for c in pool if lab[c]]; W = [c for c in pool if not lab[c]]
            if not C or not W:
                continue
            cov["generic"] += ninf["generic"] > 0; cov["union"] += ninf["generic"] + ninf["diff"] > 0
            J = {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in pool}
            Eu = {c: Es["generic"][c] + Es["diff"][c] for c in pool}
            if balanced:
                rng = random.Random(f"{t}-v2")
                subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
            else:
                subs = [pool]
            rs = []
            for S in subs:
                l = {c: lab[c] for c in S}; j = {c: J[c] for c in S}; eg = {c: Es["generic"][c] for c in S}; eu = {c: Eu[c] for c in S}
                rs.append({"Random": st.mean(l.values()), "J": select(j, l, S), "E_generic": select(eg, l, S),
                           "F(E_generic,J)": select(fuse(eg, j), l, S), "E_union": select(eu, l, S),
                           "F(E_union,J)": select(fuse(eu, j), l, S)})
            per[t] = {a: st.mean(r[a] for r in rs) for a in ARMS}
            k[t] = sum(lab.values()) if not balanced else 1
    return per, cov, k, fun


def main():
    out, rep = {}, []
    for name, role, balanced, tasks, gen, diff, judge in COLL:
        per, cov, k, fun = per_task(balanced, tasks, gen, diff, judge)
        ts = list(per)
        d = {"role": role, "n": len(ts), "n_listed": len(tasks), "cov": cov, "design": "1+3 subsets" if balanced else "natural 4-pool",
             "mean": {a: st.mean(per[t][a] for t in ts) for a in ARMS}, "funnel": fun}
        for a, b in (("F(E_union,J)", "Random"), ("F(E_union,J)", "J"), ("F(E_generic,J)", "Random"), ("E_union", "Random"),
                     ("J", "Random"), ("F(E_union,J)", "E_union")):
            d[f"{a} - {b}"] = boot([per[t][a] - per[t][b] for t in ts])
        r = d["mean"]["Random"]
        d["normlift"] = {a: (d["mean"][a] - r) / (1 - r) for a in ARMS}
        if name in TESTGRAD:
            f, pat, n = TESTGRAD[name]
            mo = re.search(pat, (X / f).read_text(), re.M)
            d["TestGRAD"] = {"acc": float(mo[1]), "n": int(mo[2]) if n is None else n, "src": f}
        if name in FROZEN:
            txt = (X / FROZEN[name]).read_text()
            chk = {a: float(re.search(r"^\s+" + re.escape(a) + r"\s+([0-9.]+)", txt, re.M)[1]) for a in ARMS}
            d["frozen_match"] = all(abs(chk[a] - d["mean"][a]) < 0.0015 for a in ARMS)
        out[name] = d
        rep.append(f"== {name} ({role}; {d['design']}): {len(ts)}/{len(tasks)} tasks; evidence generic {cov['generic']}, union {cov['union']}")
        rep.append("   " + "  ".join(f"{a} {d['mean'][a]:.3f}" for a in ARMS))
        for key in [x for x in d if " - " in x]:
            m, lo, hi = d[key]; rep.append(f"   {key:26s} {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        rep.append(f"   NormLift F(E_union,J) {d['normlift']['F(E_union,J)']:+.3f}; E_union {d['normlift']['E_union']:+.3f}")
        for v, f in fun.items():
            rep.append(f"   funnel {v:7s} probes {f['probes']}, base raised {f['base_raised'] / max(f['probes'], 1):.0%}, "
                       f"varying {f['varying']} ({f['varying'] / max(f['probes'], 1):.1%}), informative {f['informative']} "
                       f"(helpful {f['helpful']}, harmful {f['harmful']}, {f['helpful'] / max(f['helpful'] + f['harmful'], 1):.0%}), tasks {f['tasks_inf']}")
        if "TestGRAD" in d:
            rep.append(f"   TestGRAD reimpl {d['TestGRAD']['acc']:.3f} (n={d['TestGRAD']['n']}, {d['TestGRAD']['src']})")
        if "frozen_match" in d:
            rep.append(f"   reproduces frozen evaluation ({FROZEN[name]}): {d['frozen_match']}")
    txt = "\n".join(rep)
    print(txt)
    (R / "rq1_main.txt").write_text(txt + "\n")
    (R / "rq1_main.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
