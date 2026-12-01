"""Final artifact/paper consistency audit (no LLM calls, no new experiments).
1. Protocol B H1-H4 verdicts generated mechanically from results/crossmethod.json with the PLAN_crossmethod.md rules.
2. Per-task equality of native TestGRAD accuracy (stored scores) and converted-unit accuracy (rule R1).
3. Provenance: every macro used in the paper maps to a source; every obligate_experiments/results source exists and is
   tracked by git.
Usage (from leakfree_v2): VERIFIED=1 python3 m4/final_audit.py -> obligate_experiments/results/final_audit.{md,json}
"""
from __future__ import annotations

import json
import re
import statistics as st
import subprocess
from pathlib import Path

import crossmethod as CM
import utility_phase1 as U
from v2_eval import select

R = U.R; PAPER = Path("/ARTIFACT/formalspec-paper/paper"); REPO = PAPER.parent
COLS = ("Pro", "Verified dev", "Verified fresh")


def hypotheses(x):
    A = x["A"]; out = {}
    # H1: R3 delta vs J does not have CI above 0
    h1 = {n: A[n]["TG"]["delta_vs_J"]["R3"][1] <= 0 for n in COLS}
    out["H1"] = {"per_collection": h1, "replicates": sum(h1.values()) >= 2}
    # H2: leader conditions under R3, R4, R6 (collections with < 3 flips not counted) and Verified redundancy >= 80%
    lead = {}
    for n in COLS:
        d = A[n]["TG"]["decomp"]; ok = True; counted = False
        for rule in ("R3", "R4", "R6"):
            f = d.get(f"{rule}|false"); c = d.get(f"{rule}|correct")
            if f and f["flips"] >= 3:
                counted = True; ok &= f["p_leader_correct"] >= 0.5
            if c and c["flips"] >= 3:
                counted = True; ok &= (1 - c["p_leader_correct"]) >= 0.5
        lead[n] = ok if counted else None
    red = {n: A[n]["TG"]["decomp"]["R3|correct"]["nochange_share"] >= 0.8 for n in ("Verified dev", "Verified fresh")}
    lead_ok = sum(v is True for v in lead.values()) >= 2
    out["H2"] = {"leader_per_collection": lead, "leader_part": lead_ok, "redundancy_verified": red,
                 "redundancy_part": all(red.values()), "replicates": lead_ok and all(red.values()),
                 "verdict": "replicates" if lead_ok and all(red.values()) else ("partial" if lead_ok or any(red.values()) else "no")}
    # H3: q* random falls k1 -> k3 under R1, R3, R4 where strata have >= 5 tasks
    def num(b):
        return 0.0 if b == "<0.3" else (1.0 if b == ">0.9" else float(b))
    h3 = {}
    for n in COLS:
        ok = True; tested = False
        for rule in ("R1", "R3", "R4"):
            cells = {(k, tg): (b, nk) for k, tg, b, nk in x["A3"][n][rule]}
            (b1, n1), (b3, n3) = cells[(1, "random")], cells[(3, "random")]
            if b1 is None or b3 is None or n1 < 5 or n3 < 5:
                continue
            tested = True; ok &= num(b1) > num(b3)
        h3[n] = ok if tested else None
    out["H3"] = {"per_collection": h3, "replicates": sum(v is True for v in h3.values()) >= 2}
    # H4: G2x - B* >= 3 pp and recoverability < 25%
    h4 = {}
    for n in COLS:
        m = A[n]["TG"]["mean"]; b = A[n]["TG"]["B*"]
        h4[n] = (m["G2x"] - m[b]) >= 0.03 and A[n]["TG"]["recoverability"] < 0.25
    out["H4"] = {"per_collection": h4, "replicates": sum(h4.values()) >= 2}
    return out


def native_equality(P):
    data = CM.load_all(); rep = {}
    for n, D in data.items():
        diffs = []
        for T in D:
            tg = T["tg"]; nat, conv = [], []
            for S in T["subs"]:
                lab = {c: T["lab"][c] for c in S}
                sc = {c: (tg["scores"].get(c) if tg["status"].get(c) == "OK" or tg["loss"] == 1 else None) for c in S}
                if tg["loss"] == 1:
                    sc = {c: 0 for c in S}
                nat.append(select(sc, lab, S))
                conv.append(CM.acc("R1", tg["units"], S, T["J"], lab, CM.base_of(tg, S, len(tg["units"]))))
            diffs.append(abs(st.mean(nat) - st.mean(conv)))
        rep[n] = {"tasks": len(D), "max_abs_task_diff": max(diffs), "tasks_differing": sum(d > 1e-12 for d in diffs)}
        P(f"  {n}: tasks {len(D)}, tasks with any difference {rep[n]['tasks_differing']}, max |diff| {rep[n]['max_abs_task_diff']:.2e}")
    return rep


def provenance(P):
    prov = json.loads((PAPER / "generated/provenance.json").read_text())
    tex = "".join(p.read_text() for p in list((PAPER / "sections").glob("*.tex")) + list((PAPER / "figures").glob("*.tex")) + [PAPER / "main.tex"])
    used = set(re.findall(r"\\([A-Za-z]+)", tex)) & set(prov)
    tracked = set(subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True).stdout.split())
    missing_src, untracked = set(), set()
    for mac in used:
        src = prov[mac]
        for f in re.findall(r"obligate_experiments/results/[\w./-]+", src):
            p = REPO / "experiments" / f
            if not p.exists():
                missing_src.add(f)
            elif f"experiments/{f}" not in tracked:
                untracked.add(f)
    P(f"  macros used in the paper: {len(used)}; missing result files: {sorted(missing_src)}; untracked: {sorted(untracked)}")
    return {"used": len(used), "missing": sorted(missing_src), "untracked": sorted(untracked)}


def main():
    rep = []; P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    x = json.load(open(R / "crossmethod.json"))
    H = hypotheses(x)
    P("# Protocol B hypotheses (mechanical, PLAN_crossmethod.md rules)")
    for h, v in H.items():
        P(f"  {h}: {json.dumps(v)}")
    P("\n# Native vs converted TestGRAD accuracy (per task)")
    NE = native_equality(P)
    P("\n# Provenance of paper macros")
    PV = provenance(P)
    md = ["# Final audit", "", "## Protocol B (TestGRAD evidence) - generated from `results/crossmethod.json`", "",
          "| Hypothesis | Pro | Verified dev | Verified fresh | Verdict |", "|---|---|---|---|---|"]
    f = lambda b: "n/c" if b is None else ("yes" if b else "no")
    for h in ("H1", "H3", "H4"):
        pc = H[h]["per_collection"]; md.append(f"| {h} | " + " | ".join(f(pc[n]) for n in COLS) + f" | {'replicates' if H[h]['replicates'] else 'not replicated'} |")
    l2 = H["H2"]["leader_per_collection"]; r2 = H["H2"]["redundancy_verified"]
    md.append("| H2 leader asymmetry | " + " | ".join(f(l2[n]) for n in COLS) + f" | {'part holds' if H['H2']['leader_part'] else 'part fails'} |")
    md.append("| H2 redundancy (>=80%) | n/a | " + f(r2["Verified dev"]) + " | " + f(r2["Verified fresh"]) + f" | {'part holds' if H['H2']['redundancy_part'] else 'part fails'} |")
    md.append(f"| H2 overall | | | | {H['H2']['verdict']} |")
    md += ["", "n/c: not counted (fewer than 3 selection-changing verdicts, or a stratum with fewer than 5 tasks).", "",
           "## Native vs converted TestGRAD accuracy", ""] + [f"- {n}: {v['tasks']} tasks, {v['tasks_differing']} differ (max {v['max_abs_task_diff']:.1e})" for n, v in NE.items()]
    md += ["", "## Provenance", "", f"- {PV['used']} macros used; missing result files: {PV['missing'] or 'none'}; untracked: {PV['untracked'] or 'none'}"]
    (R / "final_audit.md").write_text("\n".join(md) + "\n")
    (R / "final_audit.json").write_text(json.dumps({"hypotheses": H, "native_equality": NE, "provenance": PV}, indent=1, default=str))


if __name__ == "__main__":
    main()
