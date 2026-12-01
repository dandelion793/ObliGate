"""Direction 2 diagnostic: where discrimination is lost (no LLM). R_reach, R_diff|reach, R_valid|diff.

valid   = probe returns (no exception) on the unchanged code
reach   = probe executes an added/changed line of at least one candidate (line trace, function bodies only)
diff    = outputs differ among candidates (stable probes, as load_probes)
judged  = checker verdict separates candidates (or automatic PRESERVE); helpful = rejects incorrect more than correct
Usage: python3 m4/reach_eval.py <v3_dev dir> <variant> [<variant> ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from v3_eval import CONTESTED, rows_by_task, verdicts  # noqa: E402


def main():
    d = Path(sys.argv[1])
    for v in sys.argv[2:]:
        q = rows_by_task(d / f"oracle_{v}.jsonl", False)
        n = dict.fromkeys(("probes", "valid", "reach", "reach_valid", "diff", "diff_reach", "diff_noreach", "judged",
                           "helpful", "harmful", "tasks", "t_reach", "t_diff", "t_judged"), 0)
        for t in CONTESTED:
            tf = d / f"trace_{v}" / f"{t}.jsonl"
            pd = d / f"run_{v}" / "tasks" / t / "probes"
            if not tf.exists() or not (pd / "base.json").exists():
                continue
            tr = {r["cid"]: r for r in map(json.loads, tf.open())}
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
            lab = {c: rows[c]["label"] for c in rows}
            reached = set()
            for c, r in tr.items():
                ch = {(f, ln) for f, lines in r.get("changed", {}).items() for ln in lines}
                for p, o in r.get("obs", {}).items():
                    if any(tuple(x.rsplit(":", 1)[0:1]) + (int(x.rsplit(":", 1)[1]),) in ch for x in o.get("trace", [])):
                        reached.add(p)
            n["tasks"] += 1
            tr_any = tj = False
            for p, b in base.items():
                n["probes"] += 1
                val = not b["out"].startswith("EXC")
                n["valid"] += val; n["reach"] += p in reached; n["reach_valid"] += val and p in reached
                if p in varying:
                    n["diff"] += 1; n["diff_reach"] += p in reached; n["diff_noreach"] += p not in reached
                if p in ver:
                    acc = ver[p][0]
                    o = {c: rows[c]["obs"][p]["out"] for c in rows if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                    good = {c: x in acc for c, x in o.items()}
                    if len(set(good.values())) == 2:
                        n["judged"] += 1; tj = True
                        C = [c for c in good if lab[c]]; W = [c for c in good if not lab[c]]
                        fw = sum(not good[c] for c in W) / max(len(W), 1); fc = sum(not good[c] for c in C) / max(len(C), 1)
                        n["helpful"] += fw > fc; n["harmful"] += fc > fw
                tr_any |= p in reached
            n["t_reach"] += tr_any; n["t_diff"] += any(p in varying for p in base); n["t_judged"] += tj
        P = lambda a, b: f"{a}/{b} = {a / max(b, 1):.1%}"
        print(f"== {v} (tasks {n['tasks']}, probes {n['probes']})")
        print(f"  valid on base          {P(n['valid'], n['probes'])}")
        print(f"  R_reach                {P(n['reach'], n['probes'])}   (among valid: {P(n['reach_valid'], n['valid'])})")
        print(f"  R_diff|reach           {P(n['diff_reach'], n['reach'])}   (diff without reach: {n['diff_noreach']})")
        print(f"  R_judged|diff          {P(n['judged'], n['diff'])}   helpful {n['helpful']}, harmful {n['harmful']}")
        print(f"  tasks: any reach {n['t_reach']}, any diff {n['t_diff']}, any judged {n['t_judged']}")


if __name__ == "__main__":
    main()
