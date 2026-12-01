"""Build the blind annotation sheet for the label audit (plan: formalspec-paper/experiments/label_audit/PLAN.md).

Usage: python3 m4/label_audit.py <m4 exp dir> <out dir>
"""
from __future__ import annotations

import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import driver  # noqa: E402
import v1_task  # noqa: E402
from eval import BALANCED  # noqa: E402
from llm_judge import source_diff  # noqa: E402
from oracle import load_probes  # noqa: E402
from oracle_eval import informative  # noqa: E402

driver.N_INCORRECT = 8
PER_REPO, N_CONTROL = 10, 10


def rejections(exp: Path, tasks: list[str], oracle: str) -> list[dict]:
    q: dict = {}
    for r in map(json.loads, (exp / oracle).open()):
        q.setdefault(r["instance_id"], {})[r["probe"]] = r
    out = []
    for t in tasks:
        varying, rows, base, sources = load_probes(exp / "run" / "tasks" / t / "probes")
        for p in varying:
            if p not in q.get(t, {}):
                continue
            ok = set(q[t][p]["checker_ok"])
            obs = {c: rows[c]["obs"][p]["out"] for c in BALANCED
                   if c in rows and rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
            v = {c: o in ok for c, o in obs.items()}
            if not informative(v):
                continue
            for c, good in v.items():
                if not good:
                    out.append({"task": t, "cid": c, "label": rows[c]["label"], "probe": p, "source": sources.get(p, ""),
                                "base": base[p]["out"], "rejected": obs[c], "accepted": sorted(ok)})
    return out


def pick(pool: list[dict], n: int, rng: random.Random, per_task: dict, seen: set) -> list[dict]:
    rng.shuffle(pool)
    got = []
    for r in pool:
        k = (r["task"], r["cid"])
        if len(got) == n:
            break
        if k in seen or per_task.get(r["task"], 0) >= 2:
            continue
        seen.add(k); per_task[r["task"]] = per_task.get(r["task"], 0) + 1
        got.append(r)
    return got


def main():
    exp, out = Path(sys.argv[1]), Path(sys.argv[2])
    rng = random.Random(0)
    pool = rejections(exp, json.loads((exp / "dev_tasks.json").read_text()), "dev_oracle.jsonl") + \
        rejections(exp, json.loads((exp / "test_done.json").read_text()), "test_oracle.jsonl")
    repo = lambda r: r["task"].split("__")[1].split("-")[0]
    per_task: dict = {}
    seen: set = set()
    cases = []
    for name in ("ansible", "internetarchive", "openlibrary", "qutebrowser"):
        cases += pick([r for r in pool if r["label"] == 1 and repo(r) == name], PER_REPO, rng, per_task, seen)
    cases += pick([r for r in pool if r["label"] == 0], N_CONTROL, rng, per_task, seen)
    rng.shuffle(cases)
    sheet = ["# Label audit sheet\n",
             "For each case choose one: `PATCH_WRONG`, `CHECKER_WRONG`, `PROBE_INVALID`, `UNSURE` (definitions in PLAN.md).",
             "Record answers in `annotations.csv`. Do not open `key.json` before finishing.\n"]
    key, rows = {}, []
    for i, c in enumerate(cases, 1):
        cid = f"L{i:02d}"
        inst = v1_task.load_task(c["task"])
        patch = {x["cid"]: x["patch"] for x in driver.sample_candidates(c["task"], exp / "run")}[c["cid"]]
        key[cid] = {"task": c["task"], "cid": c["cid"], "label": c["label"], "probe": c["probe"]}
        rows.append({"case": cid, "category": "", "notes": ""})
        fmt = lambda o: "\n".join(f"- `{x[:400]}`" for x in o) or "- (none)"
        sheet += [f"\n---\n\n## {cid}: {c['task'].split('__')[1].split('-')[0]}\n",
                  "### Change request\n", inst["problem_statement"].strip()[:1800], "\n### Requirements\n",
                  inst["requirements"].strip()[:1800], "\n### Probe\n", f"```python\n{c['source'][:2000]}\n```",
                  "\n### On the code before the change\n", f"`{c['base'][:400]}`",
                  "\n### Output the checker accepted\n", fmt(c["accepted"]),
                  "\n### Output of this patch (rejected)\n", f"`{c['rejected'][:400]}`",
                  "\n### Patch (source files)\n", f"```diff\n{source_diff(patch, limit=3500)}\n```\n"]
    (out / "annotation_sheet.md").write_text("\n".join(sheet))
    (out / "key.json").write_text(json.dumps(key, indent=1))
    with (out / "annotations.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, ["case", "category", "notes"]); w.writeheader(); w.writerows(rows)
    n = sum(r["label"] == 1 for r in cases)
    print(f"pool {len(pool)} rejections ({sum(r['label'] == 1 for r in pool)} on label-correct); sheet {len(cases)} cases ({n} label-correct)")
    print({r: sum(repo(c) == r and c["label"] == 1 for c in cases) for r in ("ansible", "internetarchive", "openlibrary", "qutebrowser")})


if __name__ == "__main__":
    main()
