"""Contract checking for probe evidence (exploration; plan: formalspec-paper/experiments/m4_contract/PLAN.md).

One task-level behavioural contract is written from the task text and base-commit repository evidence, with no candidate
patch or probe output in view. Each differing probe is then compiled against that contract into a boolean expression, or
"not determined". m4/oracle.py's whitelisted evaluator and unanimity rule decide the verdict.

Usage: python3 m4/contract.py <m4 run dir> <task list json> <out dir> [--workers 8]
Output: <out dir>/contracts.jsonl, compiled.jsonl, spend.json (rows in compiled.jsonl match oracle.py's format)
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import gen_repro  # noqa: E402
import v1_task  # noqa: E402
from oracle import load_probes, _json, N_SAMPLES  # noqa: E402

CONTRACT = """Write a behavioural contract for the change request below. It will be used to check an implementation's observed
behaviour, so it must state only what can be justified. You see no implementation of the change.

# Change request
{task}

# Requirement ledger
{ledger}

# Repository evidence at the current, unchanged commit
{evidence}

Return JSON only:
{{"clauses": [{{"id": "C01", "kind": "mandated|conventional", "subject": "<function, class, or behaviour>",
               "statement": "<checkable statement: inputs or condition, then required result or error>",
               "basis": "<requirement ID, or quoted repository examples>"}}, ...],
  "open": ["<behaviour the request and repository leave unspecified>", ...]}}
Rules:
- `mandated`: the change request states it. The basis is a requirement ID or a short quotation of the request.
- `conventional`: the request is silent, but the repository consistently does this. The basis must quote at least two distinct
  examples with file paths. One example is not a convention.
- Do not guess. If an implementation could reasonably go either way, put it in `open`, not in a clause.
- Do not constrain internal details the request leaves free: helper names, call counts, exact wording of messages, ordering
  that is not specified.
- Write 5-20 clauses."""

COMPILE = """A probe observed an implementation of a change. Decide whether the contract below determines its result.
You do not see the implementation's result.

# Contract
{contract}

# Probe
```python
{source}
```

# The same probe on the code BEFORE the change
{base}

If one or more clauses determine the result, write a Python boolean expression that is True exactly when a result satisfies
those clauses. It uses `v` (the value the probe returned, as decoded JSON; None if it raised) and `exc` (the exception type name
as a string, or None if it returned). Constrain ONLY what the clauses state. Use only literals, comparisons, boolean operators,
indexing, comprehensions, len/str/int/float/bool/list/dict/set/tuple/sorted/any/all/abs/min/max/sum, and the methods
get/keys/values/items/startswith/endswith/lower/upper/strip/split/count/find.
If no clause determines the result, or it is listed as open, or the probe does not exercise the clause, say so.
Reply with JSON only: {{"determined": true|false, "expect": "<expression or empty>", "basis": ["C01", ...]}}"""


def callers(inst: dict, g: dict) -> str:
    cache = rp._repo_cache(inst["repo"])
    names = list(dict.fromkeys(l.split(": ", 1)[0] for l in g.get("symbol_locations") or []))[:6]
    out = []
    for n in names:
        r = subprocess.run(["git", "grep", "-n", "-w", "-e", n, inst["base_commit"], "--", "*.py"], cwd=cache,
                           capture_output=True, text=True, timeout=120)
        hits = [h.split(":", 1)[1] for h in r.stdout.splitlines()][:8]
        if hits:
            out.append(f"## Uses of {n}\n" + "\n".join(h[:160] for h in hits))
    return "\n".join(out) or "(none found)"


def evidence(inst: dict, g: dict) -> str:
    ctx = g.get("context") or {}

    def head(p: str, n: int) -> str:
        txt = rp._read_file_at_commit(inst["repo"], inst["base_commit"], p)
        return "\n".join((txt or "(missing)").splitlines()[:n])
    src = [f"### {p}\n```python\n{head(p, 300)}\n```" for p in ctx.get("source_files", [])[:4]]
    tests = list(dict.fromkeys([ctx.get("style_test_file", "")] + [n.split("::")[0] for n in g.get("regression_tests", [])]))
    tst = [f"### {p}\n```python\n{head(p, 120)}\n```" for p in tests if p][:3]
    return "\n\n".join(["## Source"] + src + ["## Existing tests"] + tst + [callers(inst, g)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ts = json.loads(Path(a.tasks).read_text())
    cf, pf = out / "contracts.jsonl", out / "compiled.jsonl"
    have = {r["instance_id"]: r for r in map(json.loads, cf.open())} if cf.exists() else {}
    rp._reset_token_usage()

    def make(t):
        inst = v1_task.load_task(t)
        g = json.loads((run / "tasks" / t / "A4" / "repro.json").read_text())
        ledger = "\n".join(f"- {o['id']}: {o['text']}" for o in gen_repro._obligations(inst["requirements"])) or "(none)"
        msg = CONTRACT.format(task=v1_task.instruction_text(inst), ledger=ledger, evidence=evidence(inst, g))
        return {"instance_id": t, "contract": _json(rp._call_llm([{"role": "user", "content": msg}], temperature=0.0,
                                                                  max_tokens=3500))}
    with ThreadPoolExecutor(a.workers) as ex, cf.open("a") as fh:
        for row in ex.map(make, [t for t in ts if t not in have]):
            have[row["instance_id"]] = row
            fh.write(json.dumps(row) + "\n"); fh.flush()
    done = {(r["instance_id"], r["probe"]) for r in map(json.loads, pf.open())} if pf.exists() else set()
    jobs = []
    for t in ts:
        c = have[t]["contract"]
        if not c.get("clauses"):  # no usable contract: every probe abstains
            continue
        varying, _rows, base, sources = load_probes(run / "tasks" / t / "probes")
        text = json.dumps(c, indent=0)[:9000]
        for p in varying:
            if (t, p) not in done and not (base[p]["tag"] == "PRESERVE" and base[p]["out"].startswith("RET ")):
                jobs.append((t, p, base[p]["tag"], sources.get(p, ""), base[p]["out"], text))
    print(f"{len(have)} contracts; {len(jobs)} probes to compile", flush=True)

    def comp(job):
        t, p, tag, src, b, text = job
        msg = COMPILE.format(contract=text, source=src, base=b[:1500])
        return {"instance_id": t, "probe": p, "tag": tag,
                "samples": [_json(rp._call_llm([{"role": "user", "content": msg}], temperature=0.5, max_tokens=500))
                            for _ in range(N_SAMPLES)]}
    with ThreadPoolExecutor(a.workers) as ex, pf.open("a") as fh:
        for row in ex.map(comp, jobs):
            fh.write(json.dumps(row) + "\n"); fh.flush()
    u = rp._TOKEN_USAGE
    sp = out / "spend.json"
    prev = json.loads(sp.read_text()) if sp.exists() else {"prompt": 0, "completion": 0}
    tot = {"prompt": prev["prompt"] + u["prompt_tokens"], "completion": prev["completion"] + u["completion_tokens"]}
    tot["usd"] = round(tot["prompt"] * 0.40e-6 + tot["completion"] * 1.20e-6, 4)
    sp.write_text(json.dumps(tot)); print("spend:", tot)


if __name__ == "__main__":
    main()
