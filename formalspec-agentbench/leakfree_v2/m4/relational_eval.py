"""Experiment B evaluation (plan: obligate_experiments/PLAN_relational.md). No LLM.
Usage: python3 m4/relational_eval.py <obligate_experiments dir>
"""
from __future__ import annotations

import csv
import json
import math
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402  (load() of DV needs Verified rows)
from dev_adjudication_eval import fuse  # noqa: E402
from gating_offline import load  # noqa: E402
from v2_eval import N_SUBSETS, select  # noqa: E402


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - h) / d, 3), round((c + h) / d, 3))


def parse(o):
    if not o or not o["out"].startswith("RET "):
        return None
    try:
        v = json.loads(o["out"][4:])
    except Exception:
        return None
    if not isinstance(v, dict) or not isinstance(v.get("holds"), list):
        return None
    return {"applicable": bool(v.get("applicable")), "violated": bool(v.get("applicable")) and not all(bool(x) for x in v["holds"])}


def main():
    O = Path(sys.argv[1]); base = O / "proposals/relational"
    rel_rows, task_rows = [], []
    viol = {"C1": {}, "C2": {}}
    for ds in ("verified", "pro"):
        for t in json.load(open(base / ds / f"sample_{ds}.json")):
            td = base / ds / t
            prop = json.loads((td / "proposal.json").read_text())
            rels = {k: v for k, v in prop["relations"].items() if isinstance(v, dict)}
            ex = json.loads((td / "exec.json").read_text()) if (td / "exec.json").exists() else {"results": {}, "labels": {}}
            jd = json.loads((td / "judges.json").read_text()) if (td / "judges.json").exists() else {}
            lab = ex["labels"]
            tr = {"dataset": ds, "task": t, "n_mr": len(rels), "explicit": 0, "trusted_exec": 0, "useful": 0,
                  "correct_wrongly_rejected": 0}
            for k, v in rels.items():
                j = jd.get(k, {})
                yes = [bool((j.get(m) or {}).get("explicit")) for m in ("qwen-plus", "glm-5.1")] if "skipped" not in j else [False, False]
                explicit = bool(v.get("quote_ok")) and all(yes)
                runs = {c: parse(r.get("obs", {}).get(k)) for c, r in ex["results"].items() if r.get("status") == "OK"}
                cand = {c: x for c, x in runs.items() if c != "base" and x is not None}
                executable = bool(cand)
                applicable = any(x["applicable"] for x in cand.values())
                vio = {c for c, x in cand.items() if x["violated"]}
                appl = {c for c, x in cand.items() if x["applicable"]}
                disc = bool(vio) and bool(appl - vio)
                safe = all(not lab.get(c) for c in vio)
                trusted = explicit and executable and applicable
                wrong = sum(1 for c in vio if lab.get(c))
                rel_rows.append({"dataset": ds, "task": t, "mr": k, "type": v.get("type"), "support": v.get("support"),
                                 "quote_ok": bool(v.get("quote_ok")), "judge_qwen": yes[0], "judge_glm": yes[1],
                                 "explicit": explicit, "executable": executable, "applicable": applicable,
                                 "discriminating": disc, "safe": safe, "trusted": trusted, "n_violated": len(vio),
                                 "correct_violated": wrong, "base": (runs.get("base") or {}).get("violated")})
                tr["explicit"] += explicit; tr["trusted_exec"] += trusted
                tr["useful"] += trusted and disc and safe
                tr["correct_wrongly_rejected"] += wrong if trusted else 0
                for arm, ok in (("C1", trusted), ("C2", executable and applicable)):
                    if ok:
                        for c in vio:
                            viol[arm].setdefault(t, {}).setdefault(c, 0); viol[arm][t][c] += 1
            task_rows.append(tr)
    summ = {}
    for ds in ("verified", "pro"):
        T = [r for r in task_rows if r["dataset"] == ds]; n = len(T)
        y = {"Y_explicit": sum(r["explicit"] > 0 for r in T), "Y_executable": sum(r["trusted_exec"] > 0 for r in T),
             "Y_useful": sum(r["useful"] > 0 for r in T)}
        summ[ds] = {k: {"k": v, "n": n, "wilson95": wilson(v, n)} for k, v in y.items()}
        summ[ds]["tasks_with_any_mr"] = sum(r["n_mr"] > 0 for r in T)
        summ[ds]["n_mr"] = sum(r["n_mr"] for r in T)
        summ[ds]["correct_wrongly_rejected_by_trusted"] = sum(r["correct_wrongly_rejected"] for r in T)
    allT = task_rows
    summ["gate"] = {"G1 >=5 tasks with trusted executable MR": sum(r["trusted_exec"] > 0 for r in allT),
                    "G2 >=3 tasks with useful MR": sum(r["useful"] > 0 for r in allT),
                    "G3 trusted MR rejecting a correct candidate": sum(r["correct_wrongly_rejected"] for r in allT)}
    g = summ["gate"]; vals = list(g.values())
    summ["gate"]["PASS"] = vals[0] >= 5 and vals[1] >= 3 and vals[2] == 0
    # exploratory accuracy C0/C1/C2
    acc = {}
    for ds, key in (("verified", "DV"), ("pro", "DP")):
        D = load(key); ts = [r["task"] for r in task_rows if r["dataset"] == ds]
        per = {}
        for t in ts:
            r = D[t]
            def sel(S, arm):
                E = {c: r["E"][c] - (viol.get(arm, {}).get(t, {}).get(c, 0) if arm != "C0" else 0) for c in S}
                return select(fuse(E, {c: r["J"][c] for c in S}), r["lab"], S)
            if r["pro"]:
                C = sorted(c for c in r["S"] if r["lab"][c]); W = sorted(c for c in r["S"] if not r["lab"][c])
                rng = random.Random(f"{t}-v2")
                subs = [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)]
                per[t] = {a: st.mean(sel(s, a) for s in subs) for a in ("C0", "C1", "C2")}
            else:
                per[t] = {a: sel(r["S"], a) for a in ("C0", "C1", "C2")}
        acc[ds] = {a: round(st.mean(per[t][a] for t in ts), 3) for a in ("C0", "C1", "C2")}
    summ["accuracy_exploratory"] = acc
    R = O / "results"; R.mkdir(exist_ok=True)
    for name, rows in (("relational_relation_level.csv", rel_rows), ("relational_task_level.csv", task_rows)):
        with open(R / name, "w", newline="") as fh:
            if rows:
                w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (R / "relational_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))
    for r in rel_rows:
        print(r)


if __name__ == "__main__":
    main()
