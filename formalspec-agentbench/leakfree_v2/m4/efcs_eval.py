"""EFCS pilot evaluation (plan: obligate_experiments/PLAN_efcs.md). No LLM.
Usage: VERIFIED=1 python3 m4/efcs_eval.py <obligate_experiments dir>
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from dev_adjudication_eval import fuse  # noqa: E402
from diag_a import outcome  # noqa: E402
from gating_offline import load  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import boot, rows_by_task, score, verdicts  # noqa: E402

PRICE = (0.40e-6, 1.20e-6)


def main():
    O = Path(sys.argv[1]); E = O / "efcs"
    tasks = json.load(open(E / "tasks.json"))
    DV = load("DV")
    res, summ = {}, {}
    # B2 search-level rates (traced search runs)
    att = [a for t in tasks for a in json.loads((E / "search" / t / "b2.json").read_text())["attempts"]]
    valid = [a for a in att if a["valid"]]
    summ["B2_search"] = {"attempts": len(att), "valid": len(valid), "mutation_validity_rate": round(len(valid) / max(len(att), 1), 3),
                         "differing": sum(a["diff"] for a in valid),
                         "mutation_disagreement_rate": round(sum(a["diff"] for a in valid) / max(len(valid), 1), 3),
                         "seeds": len({(a["seed"], t) for t in tasks for a in json.loads((E / 'search' / t / 'b2.json').read_text())["attempts"]}),
                         "seeds_turned_differing": sum(1 for t in tasks for s in {a["seed"] for a in json.loads((E / 'search' / t / 'b2.json').read_text())["attempts"]}
                                                       if any(a["diff"] and a["valid"] and a["seed"] == s for a in json.loads((E / 'search' / t / 'b2.json').read_text())["attempts"]))}
    for arm in ("B1", "B2"):
        q = rows_by_task(E / f"oracle_{arm}.jsonl", False)
        per, tok, n_new, n_valid_diff = {}, 0, 0, 0
        n_ran = n_val = n_def = 0
        gain = celim = 0; false_el = 0; judged = helpful = harmful = 0
        for t in tasks:
            meta = json.loads((E / "search" / t / f"{arm.lower()}.json").read_text())
            u = meta["usage"]; tok += u["prompt_tokens"] * PRICE[0] + u["completion_tokens"] * PRICE[1]
            pd = E / f"run_{arm}" / "tasks" / t / "probes"
            issue = verified_task._rows()[t]["problem_statement"]
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
            S = sorted(rows); lab = {c: rows[c]["label"] for c in S}
            n_new += len(base)
            b1_, b2_ = json.loads((pd / "base.json").read_text())
            allp = set(b1_.get("obs", {})) | set(b2_.get("obs", {}))
            n_ran += len(allp)
            n_val += sum(any(outcome(rows[c]["obs"][p]["out"], issue) in ("RET", "program_exception")
                                                                       for c in S if p in rows[c].get("obs", {})) for p in allp)
            import re as _re
            n_def += len(set(_re.findall(r"def (probe_\w+)\(", (pd / "probe_m4.py").read_text())))
            vd = [p for p in varying if any(outcome(rows[c]["obs"][p]["out"], issue) in ("RET", "program_exception")
                                           for c in S if p in rows[c].get("obs", {}))]
            n_valid_diff += len(vd); gain += bool(vd)
            ce = False
            for p in ver:
                o = {c: rows[c]["obs"][p]["out"] for c in S if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                good = {c: x in ver[p][0] for c, x in o.items()}
                if len(set(good.values())) < 2:
                    continue
                judged += 1
                rej_c = [c for c in good if lab[c] and not good[c]]; rej_w = [c for c in good if not lab[c] and not good[c]]
                false_el += bool(rej_c); ce |= bool(rej_w) and not rej_c
                C = [c for c in good if lab[c]]; W = [c for c in good if not lab[c]]
                fw = len(rej_w) / max(len(W), 1); fc = len(rej_c) / max(len(C), 1)
                helpful += fw > fc; harmful += fc > fw
            celim += ce
            En, _, _, _, _ = score(S, rows, varying, ver, lab)
            r = DV[t]; J = {c: r["J"][c] for c in S}
            Eb = {c: r["E"][c] for c in S}; Ea = {c: r["E"][c] + En[c] for c in S}
            per[t] = {"B0": select(fuse(Eb, J), lab, S), arm: select(fuse(Ea, J), lab, S), "random": st.mean(lab.values()),
                      "valid_diff": bool(vd), "celim": ce}
        res[arm] = per
        summ[arm] = {"probes_defined": n_def, "probes_ran": n_ran, "probes_valid": n_val,
                     "probe_validity_rate": round(n_val / max(n_def, 1), 3),
                     "valid_differing_per_valid_probe": round(n_valid_diff / max(n_val, 1), 3),
                     "new_probes": n_new, "new_valid_differing_probes": n_valid_diff, "task_level_gain": gain,
                     "judged_verdicts": judged, "helpful": helpful, "harmful": harmful,
                     "correct_elimination_tasks": celim, "false_eliminations": false_el, "usd": round(tok, 3),
                     "accuracy_B0": round(st.mean(per[t]["B0"] for t in tasks), 3),
                     "accuracy_with_arm": round(st.mean(per[t][arm] for t in tasks), 3)}
    for arm in ("B1", "B2"):
        a = summ[arm]
        a["differing_tasks_per_usd"] = round(a["task_level_gain"] / a["usd"], 1)
        a["correct_elimination_tasks_per_usd"] = round(a["correct_elimination_tasks"] / a["usd"], 1)
    d = [float(res["B2"][t]["valid_diff"]) - float(res["B1"][t]["valid_diff"]) for t in tasks]
    m, lo, hi = boot(d); summ["task_gain_B2_minus_B1"] = [round(m, 3), round(lo, 3), round(hi, 3)]
    d = [res["B2"][t]["B2"] - res["B1"][t]["B1"] for t in tasks]
    m, lo, hi = boot(d); summ["accuracy_B2_minus_B1"] = [round(m, 3), round(lo, 3), round(hi, 3)]
    b1, b2 = summ["B1"], summ["B2"]
    rule = {"(1) B2 task gain > B1": b2["task_level_gain"] > b1["task_level_gain"],
            "(2) B2 correct-elimination tasks > B1": b2["correct_elimination_tasks"] > b1["correct_elimination_tasks"],
            "(3) B2 false eliminations < B2 correct-elimination tasks": b2["false_eliminations"] < b2["correct_elimination_tasks"]}
    summ["continue_rule"] = {**rule, "CONTINUE": all(rule.values())}
    (O / "results").mkdir(exist_ok=True)
    (O / "results/efcs_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
