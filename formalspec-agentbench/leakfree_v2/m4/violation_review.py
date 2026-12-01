"""Per-requirement violation review with verified citations (plan: formalspec-paper/experiments/m4_violation/PLAN.md).

One call per (candidate, requirement). The model looks for a violation of that requirement and must cite it:
a CONTRADICTION quotes a diff line, an OMISSION quotes the requirement. A program verifies each citation.
Usage: python3 m4/violation_review.py <m4 dir> <task list json> <out dir> --cap-usd 6 [--dry-run]
Output: <out dir>/calls.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openai import OpenAI

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import v1_task  # noqa: E402
from driver import sample_candidates  # noqa: E402
from eval import BALANCED  # noqa: E402
from literal_eval import tokens  # noqa: E402
from llm_judge import source_diff  # noqa: E402
from oracle import load_probes  # noqa: E402

USD_IN, USD_OUT = 0.40e-6, 1.20e-6
PROMPT = """You are checking ONE requirement of a change request against a candidate patch. Assume the patch may well be
wrong: patches like this one often miss or contradict a requirement. Look hard for a violation of the requirement below.
But report one only if you can back it with a citation; otherwise answer NONE.

# Change request (for context)
{task}

# Requirement to check
{req}

# Candidate patch (source files only)
```diff
{diff}
```

Answer with one of:
- CONTRADICTION: the patch does something that violates the requirement. "quote" must be one line copied exactly from the
  diff above (with or without its leading + or -).
- OMISSION: the patch does not implement something the requirement asks for. "quote" must be the exact words of the
  requirement that are not implemented.
- NONE: no violation you can cite.
Reply with JSON only: {{"verdict": "CONTRADICTION|OMISSION|NONE", "quote": "...", "explanation": "<one sentence>"}}"""


def requirements(raw: str) -> list[str]:
    """Requirement bullets; decodes the JSON-quoted strings that the frozen splitter left as one item."""
    try:
        dec = json.loads(raw)
        raw = dec if isinstance(dec, str) else raw
    except (TypeError, ValueError):
        pass
    items = [re.sub(r"^\s*(?:[-*+] |\d+[.)] )", "", l).strip() for l in raw.splitlines()]
    return [i for i in items if i] or ([raw.strip()] if raw.strip() else [])


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def verify(reply: dict, req: str, diff: str) -> bool:
    v, q = reply.get("verdict"), norm(str(reply.get("quote", "")).lstrip("+- "))
    if v == "CONTRADICTION":
        lines = {norm(l[1:]) if l[:1] in "+- " else norm(l) for l in diff.splitlines()}
        return len(q) >= 8 and any(q == l or (len(q) >= 20 and q in l) for l in lines if l)
    if v == "OMISSION":
        if len(q) < 8 or q not in norm(req):
            return False
        added = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
        return not any(x in added for x in tokens(q))
    return False


def parse(text: str) -> dict:
    """JSON reply; code quotes often break JSON escaping, so fall back to field-wise extraction."""
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return json.loads(m.group(0), strict=False)
    except (AttributeError, ValueError):
        pass
    v = re.search(r'"verdict"\s*:\s*"(CONTRADICTION|OMISSION|NONE)"', text)
    q = re.search(r'"quote"\s*:\s*"(.*?)"\s*,\s*"explanation"', text, re.S)
    if not v:
        return {"verdict": "UNPARSEABLE", "raw": text[:500]}
    return {"verdict": v[1], "quote": q[1].replace('\\"', '"') if q else "", "parsed": "fallback"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("m4"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--cap-usd", type=float, required=True); ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run, out = Path(a.m4) / "run", Path(a.out)
    tasks = json.loads(Path(a.tasks).read_text())
    random.Random("violation-order").shuffle(tasks)
    f = out / "calls.jsonl"
    prev = [json.loads(l) for l in f.open()] if f.exists() else []
    done = {(r["instance_id"], r["cid"], r["req_index"]) for r in prev}
    spent = sum(r["input_tokens"] * USD_IN + r["output_tokens"] * USD_OUT for r in prev)
    client = OpenAI(api_key=os.environ.get("QWEN_API_KEY", ""), base_url=rp._QWEN_BASE_URL, timeout=600, max_retries=3)

    def one(job):
        t, cid, i, req, diff, task, n = job
        x = client.chat.completions.create(model="qwen-plus", temperature=0.0, max_tokens=400,
                                           messages=[{"role": "user", "content": PROMPT.format(task=task, req=req, diff=diff)}])
        text = x.choices[0].message.content
        j = parse(text)
        return {"instance_id": t, "cid": cid, "req_index": i, "n_reqs": n, **j, "verified": verify(j, req, diff),
                "input_tokens": x.usage.prompt_tokens, "output_tokens": x.usage.completion_tokens}
    for t in tasks:
        inst = v1_task.load_task(t)
        reqs = requirements(inst["requirements"])
        _, rows, _, _ = load_probes(run / "tasks" / t / "probes")
        pat = {c["cid"]: c["patch"] for c in sample_candidates(t, run)}
        task = v1_task.instruction_text(inst)
        task = task if len(task) <= 6000 else task[:6000] + "\n... [truncated]"
        jobs = [(t, c, i, r, source_diff(pat[c], 10000), task, len(reqs)) for c in BALANCED if c in rows and c in pat
                for i, r in enumerate(reqs) if (t, c, i) not in done]
        if not jobs:
            continue
        if a.dry_run:
            print(t, len(reqs), "reqs", len(jobs), "calls"); print(PROMPT.format(task=jobs[0][5], req=jobs[0][3], diff=jobs[0][4])[:2500]); return
        if spent >= a.cap_usd:
            print("[stop] cap reached before", t); break
        with ThreadPoolExecutor(a.workers) as ex, f.open("a") as fh:
            for row in ex.map(one, jobs):
                spent += row["input_tokens"] * USD_IN + row["output_tokens"] * USD_OUT
                fh.write(json.dumps(row) + "\n")
        print(f"[task] {t[:60]} reqs {len(reqs)} calls {len(jobs)} spent ${spent:.2f}", flush=True)


if __name__ == "__main__":
    main()
