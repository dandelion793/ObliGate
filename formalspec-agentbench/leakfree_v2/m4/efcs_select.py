"""EFCS step 0: label-free task and seed selection on Verified dev (plan: obligate_experiments/PLAN_efcs.md). No LLM.

Seed = probe (Original or S4 set) that is valid, reaches a changed line of >= 1 candidate, and gives the same output
on all candidates. Eligible task = all 4 candidates ran OK in both sets, >= 1 seed, and the existing differing probes
of both sets do not already split the 4 candidates into 4 distinct behaviour classes.
Tasks: SHA256("obligate-efcs-20261112|" + task) ascending, first 20 eligible.
Seeds per task: <= 3, deduplicated by (set of reached (file, line) per candidate, base output); ranked by number of
candidates reached (desc), then SHA256(task|set|probe).
Usage: python3 m4/efcs_select.py <v3_dev dir> <out json>
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from diag_a import outcome, regions  # noqa: E402
from driver import sample_candidates  # noqa: E402
from oracle import load_probes  # noqa: E402
from v3_eval import CONTESTED  # noqa: E402

H = lambda s: hashlib.sha256(s.encode()).hexdigest()


def main():
    d, out = Path(sys.argv[1]), Path(sys.argv[2])
    elig = {}
    for t in CONTESTED:
        issue = verified_task._rows()[t]["problem_statement"]
        seeds, sig, ok = [], {}, True
        for v in ("generic", "diff"):
            pd, tf = d / f"run_{v}/tasks/{t}/probes", d / f"trace_{v}/{t}.jsonl"
            if not (pd / "base.json").exists() or not tf.exists():
                ok = False; break
            varying, rows, base, _ = load_probes(pd)
            S = sorted(rows)
            if len(S) != 4 or any(rows[c]["status"] != "OK" for c in S):
                ok = False; break
            for c in S:
                sig.setdefault(c, []).extend(rows[c]["obs"].get(p, {}).get("out") for p in sorted(varying))
            tr = {r["cid"]: r for r in map(json.loads, tf.open())}
            reg = {c["cid"]: regions(c["patch"]) for c in sample_candidates(t, d / f"run_{v}")}
            for p, b in base.items():
                if p in varying:
                    continue
                outs = {rows[c]["obs"].get(p, {}).get("out") for c in S}
                if None in outs or len(outs) != 1:
                    continue
                if outcome(next(iter(outs)), issue) not in ("RET", "program_exception"):
                    continue
                hit = {}
                for c in S:
                    lines = {(x.rsplit(":", 1)[0], int(x.rsplit(":", 1)[1])) for x in tr.get(c, {}).get("obs", {}).get(p, {}).get("trace", [])}
                    h = sorted(lines & reg.get(c, set()))
                    if h:
                        hit[c] = [f"{f}:{ln}" for f, ln in h]
                if hit:
                    seeds.append({"set": v, "probe": p, "out": next(iter(outs)), "reached": hit})
        if not ok or not seeds:
            continue
        if len({tuple(x) for x in sig.values()}) >= 4:
            continue  # already fully separated
        seen, pick = set(), []
        for s in sorted(seeds, key=lambda s: (-len(s["reached"]), H(f"{t}|{s['set']}|{s['probe']}"))):
            key = (json.dumps(s["reached"], sort_keys=True), s["out"])
            if key in seen:
                continue
            seen.add(key); pick.append(s)
            if len(pick) == 3:
                break
        elig[t] = pick
    order = sorted(elig, key=lambda t: H("obligate-efcs-20261112|" + t))
    sel = {t: elig[t] for t in order[:20]}
    Path(out).write_text(json.dumps({"eligible": len(elig), "tasks": sel}, indent=1))
    print(f"eligible {len(elig)} of {len(CONTESTED)}; selected {len(sel)}; seeds {sum(len(v) for v in sel.values())}")


if __name__ == "__main__":
    main()
