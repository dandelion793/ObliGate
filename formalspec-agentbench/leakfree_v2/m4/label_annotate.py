"""Model pre-annotation for the label audit (plan: formalspec-paper/experiments/label_audit/PLAN.md).

Sends each case of annotation_sheet.md, with no label information, to one OpenAI model. key.json is never read.
Usage: python3 m4/label_annotate.py <audit dir> <model> [--workers 4]
Output: <audit dir>/model_<model>.jsonl with raw replies and token usage.
"""
from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openai import OpenAI

INSTR = """You are auditing one rejection made by an automated patch checker. A probe was run on a candidate patch, and the
checker rejected this patch's output. Decide whether the rejection is justified, using only the material below. The official
verdict on the patch is not known to you and is not relevant; do not guess it.

Choose exactly one category:
- PATCH_WRONG: the rejected behavior violates the change request or breaks behavior it should keep.
- CHECKER_WRONG: the rejected behavior is acceptable, so the rejection is an error.
- PROBE_INVALID: the probe does not validly exercise the change (setup failure, wrong use of the API, environment dependence).
- UNSURE: cannot be decided from the material.

Reply with JSON only: {"category": "...", "notes": "<one or two sentences>"}

"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audit"); ap.add_argument("model")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    d = Path(a.audit)
    parts = re.split(r"(?m)^## (L\d\d): .*$", (d / "annotation_sheet.md").read_text())
    cases = {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}
    out = d / f"model_{a.model}.jsonl"
    done = {json.loads(l)["case"] for l in out.open()} if out.exists() else set()
    client = OpenAI(timeout=600, max_retries=3)

    def one(c):
        r = client.responses.create(model=a.model, input=INSTR + cases[c], reasoning={"effort": "high"})
        text = r.output_text
        m = re.search(r"\{.*\}", text, re.S)
        try:
            j = json.loads(m.group(0))
        except (AttributeError, json.JSONDecodeError):
            j = {"category": "UNPARSEABLE", "notes": text[:300]}
        u = r.usage
        return {"case": c, "model": r.model, **j, "input_tokens": u.input_tokens, "output_tokens": u.output_tokens}
    with ThreadPoolExecutor(a.workers) as ex, out.open("a") as fh:
        for row in ex.map(one, [c for c in cases if c not in done]):
            fh.write(json.dumps(row) + "\n"); fh.flush()
    rows = [json.loads(l) for l in out.open()]
    print(len(rows), "cases; tokens in", sum(r["input_tokens"] for r in rows), "out", sum(r["output_tokens"] for r in rows),
          "; served by", {r["model"] for r in rows})


if __name__ == "__main__":
    main()
