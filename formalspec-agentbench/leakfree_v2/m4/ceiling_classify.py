"""Ceiling analysis, step 2: classify why each replayed incorrect patch fails (plan: experiments/m4_ceiling/PLAN.md).

DIAGNOSTIC ONLY: shows hidden tests and the reference patch to the classifier.
Usage: python3 m4/ceiling_classify.py <out dir> <model> --cap-usd 3
Output: <out dir>/class_<model>.jsonl
"""
from __future__ import annotations

import argparse
import json
import math
import os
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
from llm_judge import source_diff  # noqa: E402

M4 = Path("/ARTIFACT/formalspec-paper/experiments/m4_decisive/run")
PRICES = {"gpt": (5e-6, 30e-6), "qwen": (0.40e-6, 1.20e-6)}
CATS = ("STATED", "INFERABLE", "UNDETERMINED", "NOT_PATCH_DEFECT", "UNSURE")
PROMPT = """A candidate patch for the change request below was judged incorrect because hidden tests failed. You see the hidden
tests, their output on the candidate, and the reference patch. Decide WHY it fails, from the point of view of a careful
engineer who had only the change request and the repository at the base commit, not the hidden tests or the reference.

Beware hindsight: knowing the tests makes their expectations look obvious. Count a detail as determined only if the change
request states it, or the repository plainly fixes it (an existing API it must use, an existing convention every similar case
follows, or a behaviour that must not change).

Choose exactly one category:
- STATED: the failure violates something the change request states.
- INFERABLE: not stated, but plainly fixed by the repository as described above.
- UNDETERMINED: the change request and repository leave more than one reasonable choice, and the test pins one of them
  (a name, a message, a format, an order, an edge case the request does not mention).
- NOT_PATCH_DEFECT: the failure comes from the environment or is unrelated to the patch.
- UNSURE: the material does not let you decide.

# Change request
{task}

# Candidate patch (source files)
```diff
{cand}
```

# Hidden tests that failed ({n} of {total} expected)
{failed}

# Test output (tail)
```
{out}
```

# Hidden test changes
```diff
{tests}
```

# Reference patch
```diff
{gold}
```

Reply with JSON only: {{"category": "...", "failing_behavior": "<what the test expects that the patch does not do>", "why": "<one or two sentences>"}}"""


def clip(s, n):
    return s if len(s) <= n else s[:n] + "\n... [truncated]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("model"); ap.add_argument("--cap-usd", type=float, required=True)
    a = ap.parse_args()
    out = Path(a.out)
    from datasets import load_dataset
    ds = load_dataset("ScaleAI/SWE-bench_Pro", "v1", split="test")
    rows = {r["instance_id"]: r for r in ds.select_columns(["instance_id", "patch", "test_patch"])}
    cases = [r for r in map(json.loads, (out / "replay.jsonl").open()) if r["reproduced"]]
    f = out / f"class_{a.model}.jsonl"
    done = {json.loads(l)["instance_id"] for l in f.open()} if f.exists() else set()
    gpt = a.model.startswith("gpt")
    pin, pout = PRICES["gpt" if gpt else "qwen"]
    client = OpenAI(timeout=900, max_retries=3) if gpt else OpenAI(api_key=os.environ["QWEN_API_KEY"], base_url=rp._QWEN_BASE_URL, timeout=600, max_retries=3)
    spent = sum(r["input_tokens"] * pin + r["output_tokens"] * pout for r in map(json.loads, f.open())) if f.exists() else 0.0

    def one(c):
        t = c["instance_id"]
        patch = next(x["patch"] for x in sample_candidates(t, M4) if x["cid"] == c["cid"])
        msg = PROMPT.format(task=clip(v1_task.instruction_text(v1_task.load_task(t)), 6000), cand=source_diff(patch, 9000),
                            n=c["n_failed"], total=c["n_expected"], failed="\n".join(f"- {x}" for x in c["failed"][:15]),
                            out=c["stdout_tail"][-5000:], tests=clip(rows[t]["test_patch"], 7000), gold=clip(rows[t]["patch"], 7000))
        if gpt:
            x = client.responses.create(model=a.model, input=msg, reasoning={"effort": "low"}, store=False)
            text, served, ni, no = x.output_text, x.model, x.usage.input_tokens, x.usage.output_tokens
        else:
            x = client.chat.completions.create(model=a.model, messages=[{"role": "user", "content": msg}], temperature=0.0, max_tokens=800)
            text, served, ni, no = x.choices[0].message.content, x.model, x.usage.prompt_tokens, x.usage.completion_tokens
        m = re.search(r"\{.*\}", text, re.S)
        try:
            j = json.loads(m.group(0))
        except (AttributeError, ValueError):
            j = {"category": "UNPARSEABLE", "why": text[:300]}
        return {"instance_id": t, "repo": c["repo"], **j, "served_by": served, "input_tokens": ni, "output_tokens": no}
    todo = [c for c in cases if c["instance_id"] not in done]
    with ThreadPoolExecutor(4) as ex, f.open("a") as fh:
        for i in range(0, len(todo), 4):
            if spent >= a.cap_usd:
                print("[stop] cap"); break
            for row in ex.map(one, todo[i:i + 4]):
                spent += row["input_tokens"] * pin + row["output_tokens"] * pout
                fh.write(json.dumps(row) + "\n"); fh.flush()
    print(f"{a.model}: spent ${spent:.2f}")


def summarize(out):
    def exact_ci(k, n):
        def cdf(x, p):
            return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(x + 1))
        lo = 0.0 if k == 0 else next(p / 1000 for p in range(1001) if 1 - cdf(k - 1, p / 1000) >= 0.025)
        hi = 1.0 if k == n else next(p / 1000 for p in range(1000, -1, -1) if cdf(k, p / 1000) >= 0.025)
        return lo, hi
    res = {}
    for f in sorted(Path(out).glob("class_*.jsonl")):
        rows = {r["instance_id"]: r for r in map(json.loads, f.open())}
        res[f.stem[6:]] = rows
        cls = [r for r in rows.values() if r["category"] in CATS[:3]]
        print(f"\n{f.stem[6:]}: {len(rows)} cases, served by {set(r['served_by'] for r in rows.values())}")
        for c in CATS + ("UNPARSEABLE",):
            k = sum(r["category"] == c for r in rows.values())
            if k:
                print(f"  {c:17s} {k:2d}")
        k = sum(r["category"] == "UNDETERMINED" for r in cls)
        lo, hi = exact_ci(k, len(cls))
        b = k / len(cls)
        print(f"  b = UNDETERMINED / (STATED+INFERABLE+UNDETERMINED) = {k}/{len(cls)} = {b:.2f} [{lo:.2f}, {hi:.2f}]; AUC ceiling ~ {1 - b / 2:.2f} [{1 - hi / 2:.2f}, {1 - lo / 2:.2f}]")
        for rp_ in ("ansible", "openlibrary", "qutebrowser"):
            print(f"  {rp_:12s} " + " ".join(f"{c[:4]} {sum(r['category'] == c and r['repo'] == rp_ for r in rows.values())}" for c in CATS))
    if len(res) == 2:
        (m1, r1), (m2, r2) = res.items()
        ids = sorted(set(r1) & set(r2))
        agree = sum(r1[i]["category"] == r2[i]["category"] for i in ids)
        po = agree / len(ids)
        pe = sum((sum(r1[i]["category"] == c for i in ids) / len(ids)) * (sum(r2[i]["category"] == c for i in ids) / len(ids)) for c in CATS)
        print(f"\nagreement {agree}/{len(ids)}; kappa {(po - pe) / (1 - pe):.2f}")
        both = sum(r1[i]["category"] == r2[i]["category"] == "UNDETERMINED" for i in ids)
        either = sum("UNDETERMINED" in (r1[i]["category"], r2[i]["category"]) for i in ids)
        print(f"UNDETERMINED by both {both}, by either {either}")


if __name__ == "__main__":
    if sys.argv[1] == "--summary":
        summarize(sys.argv[2])
    else:
        main()
