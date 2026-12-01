"""Experiment A (protocol v1.0): layered diagnosis of the existing Verified probes (Original = v2 prompt, S4 = diff).
No LLM. Inputs: v3_dev run_{generic,diff}, oracle_{generic,diff}.jsonl, trace_{generic,diff}/ (m4/probe_trace.py).

Outcome classes (per probe, per run), fixed before computing:
  RET                       returned a value
  program_exception         any exception not below, or one whose type name occurs in the issue text
  environment_error         ImproperlyConfigured, AppRegistryNotReady, FileNotFoundError, ModuleNotFoundError, OSError, PermissionError
  construction_failure      ImportError, NameError, AttributeError, TypeError, UnboundLocalError, SyntaxError, KeyError on harness
valid   : RET or program_exception on at least one candidate
reach   : executes a changed region of at least one candidate: an added line, or for a deletion the new-file lines
          bracketing the deletion point (function bodies only, as traced)
diff    : stable outputs differ among candidates (load_probes)
judged  : non-abstaining verdict: checker accepted a non-empty set of outputs that separates candidates, or automatic
          PRESERVE (base value kept)
Usage: python3 m4/diag_a.py <v3_dev dir> <out dir>
"""
from __future__ import annotations

import csv
import json
import random
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from driver import sample_candidates  # noqa: E402
from oracle import load_probes  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402
from v3_eval import CONTESTED, boot, rows_by_task, verdicts  # noqa: E402

ENV = {"ImproperlyConfigured", "AppRegistryNotReady", "FileNotFoundError", "ModuleNotFoundError", "OSError", "PermissionError"}
CONS = {"ImportError", "NameError", "AttributeError", "TypeError", "UnboundLocalError", "SyntaxError"}


def outcome(out: str, issue: str) -> str:
    if out.startswith("RET"):
        return "RET"
    m = re.match(r"EXC ([A-Za-z_][\w.]*)", out)
    name = (m.group(1) if m else "").split(".")[-1]
    if name and re.search(r"\b" + re.escape(name) + r"\b", issue):
        return "program_exception"
    if name in ENV:
        return "environment_error"
    if name in CONS:
        return "construction_failure"
    return "program_exception" if name else "construction_failure"


def regions(patch: str) -> set:
    """(file, new-file line) of added lines, plus the new-file lines bracketing each pure deletion."""
    out, cur, ln, pending_del = set(), None, 0, False
    for line in strip_binary_hunks(patch)[0].splitlines():
        if line.startswith("+++ "):
            f = line[4:].strip(); cur = f[2:] if f.startswith("b/") and f.endswith(".py") else None; continue
        if line.startswith("@@"):
            m = re.match(r"@@ -\S+ \+(\d+)", line); ln = int(m.group(1)) if m else 0; pending_del = False; continue
        if cur is None or line.startswith(("diff --git", "--- ")):
            continue
        if line.startswith("+"):
            out.add((cur, ln)); ln += 1; pending_del = False
        elif line.startswith("-"):
            if not pending_del:
                out.add((cur, ln - 1)); out.add((cur, ln)); pending_del = True
        else:
            ln += 1; pending_del = False
    return out


def analyse(d: Path, v: str, issue_of):
    q = rows_by_task(d / f"oracle_{v}.jsonl", False)
    probes, tasks, consist = [], [], [0, 0]
    for t in CONTESTED:
        tf, pd = d / f"trace_{v}" / f"{t}.jsonl", d / f"run_{v}" / "tasks" / t / "probes"
        if not tf.exists() or not (pd / "base.json").exists():
            tasks.append({"task": t, "variant": v, "status": "missing"}); continue
        issue = issue_of(t)
        tr = {r["cid"]: r for r in map(json.loads, tf.open())}
        varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
        reg = {c["cid"]: regions(c["patch"]) for c in sample_candidates(t, d / f"run_{v}")}
        S = sorted(rows); lab = {c: rows[c]["label"] for c in S}
        for c in S:  # instrumented vs uninstrumented outputs
            for p, o in tr.get(c, {}).get("obs", {}).items():
                if p in rows[c].get("obs", {}):
                    consist[0] += 1; consist[1] += o["out"] == rows[c]["obs"][p]["out"]
        rec = []
        for p, b in base.items():
            cls = {c: outcome(rows[c]["obs"][p]["out"], issue) for c in S if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
            valid = any(x in ("RET", "program_exception") for x in cls.values())
            hit = set()
            for c in S:
                o = tr.get(c, {}).get("obs", {}).get(p, {})
                lines = {(x.rsplit(":", 1)[0], int(x.rsplit(":", 1)[1])) for x in o.get("trace", [])}
                if lines & reg.get(c, set()):
                    hit.add(c)
            judged = helpful = harmful = False
            if p in ver:
                o = {c: rows[c]["obs"][p]["out"] for c in S if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                good = {c: x in ver[p][0] for c, x in o.items()}
                if len(set(good.values())) == 2:
                    judged = True
                    C = [c for c in good if lab[c]]; W = [c for c in good if not lab[c]]
                    fw = sum(not good[c] for c in W) / max(len(W), 1); fc = sum(not good[c] for c in C) / max(len(C), 1)
                    helpful, harmful = fw > fc, fc > fw
            rec.append({"task": t, "variant": v, "probe": p, "tag": b["tag"], "base_class": outcome(b["out"], issue),
                        "valid": valid, "reach": bool(hit), "reached_candidates": sorted(hit), "diff": p in varying,
                        "judged": judged, "helpful": helpful, "harmful": harmful,
                        "classes": dict(sorted({x: sum(1 for y in cls.values() if y == x) for x in set(cls.values())}.items()))})
        probes += rec
        f = lambda k: sum(r[k] for r in rec)
        tasks.append({"task": t, "variant": v, "status": "ok", "n_all": len(rec), "n_valid": f("valid"),
                      "n_reach": sum(r["reach"] and r["valid"] for r in rec), "n_diff": f("diff"),
                      "n_reach_diff": sum(r["reach"] and r["diff"] and r["valid"] for r in rec),
                      "n_judged": f("judged"), "n_helpful": f("helpful"), "n_harmful": f("harmful"),
                      "has_valid_diff": any(r["valid"] and r["diff"] for r in rec)})
    return probes, tasks, consist


def funnel(tasks):
    ok = [t for t in tasks if t["status"] == "ok"]
    s = {k: sum(t[k] for t in ok) for k in ("n_all", "n_valid", "n_reach", "n_diff", "n_reach_diff", "n_judged", "n_helpful", "n_harmful")}
    s["R_reach"] = s["n_reach"] / max(s["n_valid"], 1)
    s["R_diff|reach"] = s["n_reach_diff"] / max(s["n_reach"], 1)
    s["R_judge|diff"] = s["n_judged"] / max(s["n_diff"], 1)
    s["helpful_share"] = s["n_helpful"] / max(s["n_helpful"] + s["n_harmful"], 1)
    s["tasks_ok"] = len(ok); s["tasks_with_valid_diff"] = sum(t["has_valid_diff"] for t in ok)
    return s


def task_rate(t, num, den):
    return t[num] / t[den] if t[den] else None


def main():
    d, out = Path(sys.argv[1]), Path(sys.argv[2])
    issue_of = lambda t: verified_task._rows()[t]["problem_statement"]
    allp, allt, summ = [], [], {}
    for v, name in (("generic", "Original"), ("diff", "S4")):
        p, t, c = analyse(d, v, issue_of)
        allp += p; allt += t
        summ[name] = funnel(t); summ[name]["instrumented_output_agreement"] = f"{c[1]}/{c[0]}"
        summ[name]["base_classes"] = {k: sum(r["base_class"] == k for r in p) for k in
                                     ("RET", "program_exception", "environment_error", "construction_failure")}
    # paired, task-level bootstrap: S4 - Original
    T = {(x["task"], x["variant"]): x for x in allt}
    pairs = {}
    for metric, (num, den) in {"R_reach": ("n_reach", "n_valid"), "R_diff|reach": ("n_reach_diff", "n_reach"),
                               "valid_diff_task": ("has_valid_diff", None)}.items():
        dd = []
        for t in CONTESTED:
            a, b = T.get((t, "generic")), T.get((t, "diff"))
            if not a or not b or a["status"] != "ok" or b["status"] != "ok":
                continue
            if den is None:
                dd.append(float(b[num]) - float(a[num])); continue
            ra, rb = task_rate(a, num, den), task_rate(b, num, den)
            if ra is not None and rb is not None:
                dd.append(rb - ra)
        m, lo, hi = boot(dd)
        pairs[metric] = {"n_tasks": len(dd), "mean": round(m, 4), "ci95": [round(lo, 4), round(hi, 4)]}
    summ["S4_minus_Original_task_level"] = pairs
    # equal-count downsampling: per task, sample k = min(n_valid) valid probes from each set, 200 repeats
    byt = {}
    for r in allp:
        if r["valid"]:
            byt.setdefault((r["task"], r["variant"]), []).append(r)
    rng = random.Random(0); reps = {"Original": [], "S4": []}
    for _ in range(200):
        acc = {"Original": [0, 0, 0], "S4": [0, 0, 0]}
        for t in CONTESTED:
            a, b = byt.get((t, "generic"), []), byt.get((t, "diff"), [])
            k = min(len(a), len(b))
            for name, L in (("Original", a), ("S4", b)):
                for r in rng.sample(L, k):
                    acc[name][0] += r["reach"]; acc[name][1] += r["reach"] and r["diff"]; acc[name][2] += r["diff"]
        for name in acc:
            reps[name].append((acc[name][0], acc[name][1], acc[name][2]))
    summ["equal_count_downsample"] = {n: {"reach": st.mean(x[0] for x in L), "reach_diff": st.mean(x[1] for x in L),
                                          "diff": st.mean(x[2] for x in L)} for n, L in reps.items()}
    (out / "results").mkdir(parents=True, exist_ok=True)
    with open(out / "results/verified_diagnostic.jsonl", "w") as fh:
        for r in allp:
            fh.write(json.dumps(r) + "\n")
    with open(out / "results/verified_probe_level.csv", "w", newline="") as fh:
        w = csv.writer(fh); keys = ["task", "variant", "probe", "tag", "base_class", "valid", "reach", "diff", "judged", "helpful", "harmful"]
        w.writerow(keys); [w.writerow([r[k] for k in keys]) for r in allp]
    with open(out / "results/verified_task_level.csv", "w", newline="") as fh:
        keys = ["task", "variant", "status", "n_all", "n_valid", "n_reach", "n_diff", "n_reach_diff", "n_judged", "n_helpful", "n_harmful", "has_valid_diff"]
        w = csv.writer(fh); w.writerow(keys); [w.writerow([x.get(k, "") for k in keys]) for x in allt]
    (out / "results/verified_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
