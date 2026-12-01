"""Requirement-level adjudication of test failures (development-set exploration, M4 v2).

A failing generated test is evidence against a candidate only if the failure shows that the candidate
violates a stated requirement. Many failures under correct patches come from tests that pin details the
requirements leave open (mock call counts, private attributes, guessed signatures, exact messages). For each
candidate, the LLM sees the requirement each failing test was written for, the test source, and the
failure trace, and labels every failure VIOLATION / OVERSPECIFIED / UNCLEAR. Only OVERSPECIFIED failures are
excused when scoring (m4/dev_adjudication_eval.py).

Variants:
  full   with the candidate's source diff (the adjudicator can check the failure against the change);
  blind  without the diff (isolates test triage from judging the patch itself).
No hidden data: the task text, generated tests, candidate patch, and their execution output only.

Usage: python3 m4/adjudicate.py <run dir> <task list json> <out jsonl> --variant full|blind [--workers 8]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import v1_task  # noqa: E402
import gen_repro  # noqa: E402
from driver import sample_candidates  # noqa: E402
from eval import FAIL  # noqa: E402
from llm_judge import source_diff  # noqa: E402

MAX_TESTS = 12  # failing tests per call; the rest stay unadjudicated (counted as failures)

PROMPT = """You are triaging failing tests for a candidate patch. The tests were generated automatically from
the change request; they can be wrong. A test failure counts against the patch ONLY if it shows that the patch
violates the change request. Decide for each failing test:
- VIOLATION: the failure shows behavior that contradicts a requirement or the specified interface, or breaks
  existing behavior that the change request does not ask to change.
- OVERSPECIFIED: the test checks something the change request does not mandate (e.g. how many times an internal
  helper or mock is called, private/internal attributes, a guessed signature, module layout or name not given in
  the interface, an exact message wording), or the test itself is wrong; a correct implementation could fail it.
- UNCLEAR: you cannot tell.

# Change request
{task}

# Requirement ledger
{ledger}
{diff_block}
# Failing tests
{tests}

Reply with JSON only: {{"tests": {{"<test id>": {{"verdict": "VIOLATION|OVERSPECIFIED|UNCLEAR", "why": "<short>"}}, ...}}}}"""

DIFF_BLOCK = """
# Candidate patch (source files only)
```diff
{diff}
```
"""
REGRESSION_NOTE = "Existing repository test (it passed before the patch). It may legitimately need to change only if the change request changes this behavior."


def failing_tests(g: dict, row: dict, obligations: dict[str, str]) -> list[dict]:
    tmap = g.get("test_obligations") or {}
    regs = set(g.get("regression_tests", []))
    out = []
    for n in g.get("fail_on_base", []) + g.get("regression_tests", []):
        if row["nodes"].get(n) not in FAIL:
            continue
        oid = tmap.get(n)
        req = REGRESSION_NOTE if n in regs else (f"{oid}: {obligations[oid]}" if oid in obligations
                                                  else "Generated from the change request (no single requirement tag).")
        d = row.get("details", {}).get(n, {})
        out.append({"id": n, "requirement": req, "source": d.get("source", "")[:2500],
                    "trace": d.get("trace", "")[-1200:], "status": row["nodes"][n]})
    return out


def render(tests: list[dict]) -> str:
    return "\n".join(f"## {t['id']}\nWritten for: {t['requirement']}\nOutcome: {t['status']}\n"
                     f"```python\n{t['source'] or '(source unavailable)'}\n```\nFailure:\n```\n{t['trace']}\n```\n"
                     for t in tests)


def adjudicate(inst: dict, patch: str, tests: list[dict], variant: str) -> dict:
    obligations = gen_repro._obligations(inst["requirements"])
    ledger = "\n".join(f"- {o['id']}: {o['text']}" for o in obligations) or "(no explicit requirements)"
    diff_block = DIFF_BLOCK.format(diff=source_diff(patch, limit=10000)) if variant == "full" else ""
    msg = PROMPT.format(task=v1_task.instruction_text(inst), ledger=ledger, diff_block=diff_block,
                        tests=render(tests[:MAX_TESTS]))
    out = rp._call_llm([{"role": "user", "content": msg}], temperature=0.0, max_tokens=1500)
    try:
        j = json.loads(re.search(r"\{.*\}", out, re.S).group(0))
        verdicts = {k: (v.get("verdict") if isinstance(v, dict) else v) for k, v in (j.get("tests") or {}).items()}
    except Exception:
        verdicts, j = {}, {"unparseable": out[:500]}
    return {"verdicts": verdicts, "raw": j}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--variant", choices=["full", "blind"], required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    done = {(r["instance_id"], r["cid"]) for r in map(json.loads, out.open())} if out.exists() else set()
    jobs = []
    for t in json.loads(Path(a.tasks).read_text()):
        td = run / "tasks" / t
        if not (td / "detail_dev.jsonl").exists():
            continue
        g = json.loads((td / "A4" / "repro.json").read_text())
        inst = v1_task.load_task(t)
        obligations = {o["id"]: o["text"] for o in gen_repro._obligations(inst["requirements"])}
        patches = {c["cid"]: c["patch"] for c in sample_candidates(t, run)}
        for row in map(json.loads, (td / "detail_dev.jsonl").open()):
            if row.get("status") != "OK" or (t, row["cid"]) in done:
                continue
            tests = failing_tests(g, row, obligations)
            if tests:
                jobs.append((t, inst, row["cid"], patches[row["cid"]], tests))
    print(f"{len(jobs)} candidates to adjudicate ({a.variant})", flush=True)
    rp._reset_token_usage()

    def go(job):
        t, inst, cid, patch, tests = job
        return {"instance_id": t, "cid": cid, "variant": a.variant, "n_failing": len(tests),
                **adjudicate(inst, patch, tests, a.variant)}
    with ThreadPoolExecutor(a.workers) as ex, out.open("a") as fh:
        for row in ex.map(go, jobs):
            fh.write(json.dumps(row) + "\n"); fh.flush()
    spend_path = run / f"spend_dev_adjudicate_{a.variant}.json"  # counted in the global $35 cap
    u = rp._TOKEN_USAGE
    prev = json.loads(spend_path.read_text()) if spend_path.exists() else {"prompt": 0, "completion": 0}
    tot = {"prompt": prev["prompt"] + u["prompt_tokens"], "completion": prev["completion"] + u["completion_tokens"]}
    tot["usd"] = round(tot["prompt"] * 0.40e-6 + tot["completion"] * 1.20e-6, 4)
    spend_path.write_text(json.dumps(tot)); print("spend:", tot)


if __name__ == "__main__":
    main()
