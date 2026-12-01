"""Case study extraction (no LLM): selection-changing false eliminations added by EFCS on top of the frozen evidence.
Lists every such unit, then dumps the full record of each (issue head, probe source, outputs per candidate, checker
acceptance, E/J/F before and after). Usage: VERIFIED=1 python3 m4/case_study.py -> results/case_study.{txt,json}
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import X, rows_by_task, verdicts  # noqa: E402
from evidence_utility import base_E, units, sel_set  # noqa: E402

V = X / "v3_dev"; OB = X / "obligate_experiments"


def probe_source(pd: Path, name: str) -> str:
    for f in sorted(pd.glob("*.py")):
        src = f.read_text()
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for n in tree.body:
            if isinstance(n, ast.FunctionDef) and n.name == name:
                return ast.get_source_segment(src, n)
    return ""


def main():
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(X / "m7_genreq_verified/judge.jsonl"))}
    tasks = json.load(open(OB / "efcs/tasks.json"))
    bq = [(r, rows_by_task(o, False)) for r, o in [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")]]
    out, rep = [], []
    for arm in ("B1", "B2"):
        run = OB / f"efcs/run_{arm}"; oq = rows_by_task(OB / f"efcs/oracle_{arm}.jsonl", False)
        for t in tasks:
            E, rows = base_E(bq, t); S = sorted(E); lab = {c: rows[c]["label"] for c in S}
            J = {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in S}
            for u in units(f"EFCS_{arm}", run, oq, t):
                rc = sum(lab[c] for c in u["rej"]); rw = len(u["rej"]) - rc
                if not (rc and not rw):
                    continue
                E2 = {c: E[c] - (c in u["rej"]) for c in E}
                if sel_set(E2, J) == sel_set(E, J):
                    continue
                p = u["id"].split("|")[2]
                pd = run / "tasks" / t / "probes"
                varying, rws, base, ver = verdicts(pd, oq.get(t, {}), 0)
                obs = {c: rws[c]["obs"][p]["out"] for c in rws if rws[c]["status"] == "OK" and p in rws[c].get("obs", {})}
                F1, F2 = fuse(E, J), fuse(E2, J)
                rec = {"arm": arm, "task": t, "probe": p, "labels": lab, "rejected": sorted(u["rej"]),
                       "accepted_outputs": sorted(ver[p][0]), "base_output": base.get(p, {}).get("out"), "outputs": obs,
                       "E_before": E, "E_after": E2, "J": J, "F_before": F1, "F_after": F2,
                       "leader_before": sorted(sel_set(E, J)), "leader_after": sorted(sel_set(E2, J)),
                       "acc_before": select(F1, lab, S), "acc_after": select(F2, lab, S),
                       "issue": verified_task.load_task(t)["problem_statement"], "probe_source": probe_source(pd, p)}
                out.append(rec)
                rep.append(f"{arm} {t} {p}: rejected {rec['rejected']} (labels {[lab[c] for c in rec['rejected']]}); "
                           f"leader {rec['leader_before']} -> {rec['leader_after']}; acc {rec['acc_before']:.3f} -> {rec['acc_after']:.3f}")
    txt = "\n".join(rep)
    print(txt)
    (OB / "results/case_study.txt").write_text(txt + "\n")
    (OB / "results/case_study.json").write_text(json.dumps(out, indent=1, default=sorted))


if __name__ == "__main__":
    main()
