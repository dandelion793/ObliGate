"""Execution-free requirement judge (development-set exploration, M4 v2).

For each candidate patch, the LLM reads the task's requirement ledger (O01, O02, ...) and the
patch diff (source files only, binary hunks removed), and judges each obligation as
SATISFIED / VIOLATED / UNCLEAR, plus an overall probability that the patch is correct.
No hidden data: only the task text and the candidate patch are shown.

Usage: python3 m4/llm_judge.py <run dir> <task list json> <out jsonl> [--workers 8]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import v1_task  # noqa: E402
import gen_repro  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402

PROMPT = """You are reviewing a candidate patch for a software change request. Judge only from the change request
and the diff; do not assume anything that the diff does not show.

# Change request
{task}

# Requirement ledger
{ledger}

# Candidate patch (source files only)
```diff
{diff}
```

For each requirement ID, decide whether the patch SATISFIES it, VIOLATES it, or it is UNCLEAR from the diff.
Then estimate the probability (0-100) that this patch fully and correctly implements the change request,
including not breaking existing behavior.
Reply with JSON only:
{{"obligations": {{"O01": "SATISFIED|VIOLATED|UNCLEAR", ...}}, "p_correct": <0-100>, "reason": "<one sentence>"}}"""

SOURCE_ONLY = re.compile(r"\.(md|txt|rst|log|json|ya?ml|cfg|ini|toml)$|(^|/)(reproduce|repro|test|tests|edge_case)[^/]*\.py$")


def source_diff(patch: str, limit: int = 14000) -> str:
    patch, _ = strip_binary_hunks(patch)
    chunks = re.split(r"(?m)^(?=diff --git )", patch)
    keep = []
    for c in chunks:
        m = re.match(r"diff --git a/(\S+) b/(\S+)", c)
        if m and SOURCE_ONLY.search(m.group(2)):
            continue  # agent notes, scratch scripts, and test files say nothing about the fix itself
        keep.append(c)
    d = "".join(keep)
    return d if len(d) <= limit else d[:limit] + "\n... [diff truncated]"


def judge(inst: dict, patch: str) -> dict:
    obligations = gen_repro._obligations(inst["requirements"])
    ledger = "\n".join(f"- {o['id']}: {o['text']}" for o in obligations) or "(no explicit requirements)"
    msg = PROMPT.format(task=v1_task.instruction_text(inst), ledger=ledger, diff=source_diff(patch))
    out = rp._call_llm([{"role": "user", "content": msg}], temperature=0.0, max_tokens=800)
    try:
        j = json.loads(re.search(r"\{.*\}", out, re.S).group(0))
    except Exception:
        j = {"obligations": {}, "p_correct": None, "reason": "unparseable"}
    obs = j.get("obligations") or {}
    j["n_obligations"] = len(obligations)
    j["sat_frac"] = (sum(v == "SATISFIED" for v in obs.values()) / len(obligations)) if obligations else None
    j["any_violated"] = any(v == "VIOLATED" for v in obs.values())
    return j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    done = {(r["instance_id"], r["cid"]) for r in map(json.loads, out.open())} if out.exists() else set()
    spend_path = run / "spend_dev_judge.json"  # counted in the global $35 cap (driver sums spend*.json)
    jobs = []
    for t in json.loads(Path(a.tasks).read_text()):
        pools = json.loads((run / "candidates" / f"{t}.json").read_text())
        rng = random.Random(f"{t}-seed0")  # identical sampling to m4/driver.py
        c, w = pools["correct"][:], pools["incorrect"][:]
        rng.shuffle(c); rng.shuffle(w)
        cands = [(f"c{i}", 1, p) for i, p in enumerate(c[:8])] + [(f"w{i}", 0, p) for i, p in enumerate(w[:8])]
        inst = v1_task.load_task(t)
        jobs += [(t, inst, cid, lab, p) for cid, lab, p in cands if (t, cid) not in done]
    rp._reset_token_usage()

    def go(job):
        t, inst, cid, lab, p = job
        return {"instance_id": t, "cid": cid, "label": lab, **judge(inst, p)}
    with ThreadPoolExecutor(a.workers) as ex, out.open("a") as fh:
        for row in ex.map(go, jobs):
            fh.write(json.dumps(row) + "\n"); fh.flush()
    u = rp._TOKEN_USAGE
    prev = json.loads(spend_path.read_text()) if spend_path.exists() else {"prompt": 0, "completion": 0}
    tot = {"prompt": prev["prompt"] + u["prompt_tokens"], "completion": prev["completion"] + u["completion_tokens"]}
    tot["usd"] = round(tot["prompt"] * 0.40e-6 + tot["completion"] * 1.20e-6, 4)
    spend_path.write_text(json.dumps(tot)); print("spend:", tot)


if __name__ == "__main__":
    main()
