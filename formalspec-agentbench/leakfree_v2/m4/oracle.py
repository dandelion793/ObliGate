"""Stage B of ObliGate v2 (formalspec-paper/experiments/m4_decisive/METHOD_V2.md): evidence oracles for probes.

requirement  blind: derives what the change request determines about a probe, without seeing candidate outputs.
             Three samples; a verdict on a candidate is trusted only when all three agree.
checker      baseline (TestGRAD/S*-style): sees the anonymised outputs and must name the acceptable ones.
Preservation evidence (PRESERVE probes, y* = base observation) needs no LLM and is computed in m4/oracle_eval.py.

Usage: python3 m4/oracle.py <run dir> <task list json> <out jsonl> [--workers 8]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import gen_repro  # noqa: E402
import v1_task  # noqa: E402
from eval import BALANCED  # noqa: E402
from probe_eval import signature  # noqa: E402

N_SAMPLES = 3

BLIND = """A probe was run on a candidate implementation of the change request below. Without seeing the candidate's
result, decide what the change request determines about that result.

# Change request
{task}

# Requirement ledger
{ledger}

# Probe
```python
{source}
```

# The same probe on the code BEFORE the change
{base}

Write a Python boolean expression that is True exactly when a result is acceptable. It uses `v` (the value the probe
returned, as decoded JSON; None if it raised) and `exc` (the exception type name as a string, or None if it returned).
Constrain ONLY what the change request determines; do not pin details it leaves open (exact wording, ordering, internal
names). Use only literals, comparisons, boolean operators, indexing, comprehensions, len/str/int/float/bool/list/dict/
set/tuple/sorted/any/all/abs/min/max/sum, and the methods get/keys/values/items/startswith/endswith/lower/upper/strip/
split/count/find.
If the change request does not determine the result, or the probe does not exercise it, say so.
Reply with JSON only: {{"determined": true|false, "expect": "<expression or empty>", "basis": "<requirement ID>"}}"""

CHECKER = """Candidate implementations of the change request below gave different results on a probe. Decide which results
are acceptable. You must name at least one.

# Change request
{task}

# Requirement ledger
{ledger}

# Probe
```python
{source}
```

# Observed results
{outputs}

Reply with JSON only: {{"acceptable": ["A", ...]}}"""

CALLS = {"len", "str", "int", "float", "bool", "list", "dict", "set", "tuple", "sorted", "any", "all", "abs", "min",
         "max", "sum"}
METHODS = {"get", "keys", "values", "items", "startswith", "endswith", "lower", "upper", "strip", "split", "count",
           "find"}
NODES = (ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.Not, ast.USub, ast.Compare, ast.Eq, ast.NotEq,
         ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Is, ast.IsNot, ast.In, ast.NotIn, ast.Name, ast.Load, ast.Store,
         ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict, ast.Subscript, ast.Slice, ast.Call, ast.Attribute,
         ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.comprehension, ast.IfExp, ast.BinOp, ast.Add, ast.Sub)


def compile_expect(expr: str):
    """Compile a model-written expression after a whitelist check; returns None if it is not allowed."""
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except (SyntaxError, ValueError):
        return None
    bound = {t.id for n in ast.walk(tree) if isinstance(n, ast.comprehension) for t in ast.walk(n.target)
             if isinstance(t, ast.Name)}
    for n in ast.walk(tree):
        if not isinstance(n, NODES):
            return None
        if isinstance(n, ast.Attribute) and n.attr not in METHODS:
            return None
        if isinstance(n, ast.Call) and not ((isinstance(n.func, ast.Name) and n.func.id in CALLS) or
                                            isinstance(n.func, ast.Attribute)):
            return None
        if isinstance(n, ast.Name) and n.id not in CALLS | {"v", "exc"} | bound:
            return None
    code = compile(tree, "<expect>", "eval")
    env = {"__builtins__": {}, **{k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k)
                                  for k in CALLS}}
    return lambda v, exc: bool(eval(code, env, {"v": v, "exc": exc}))  # noqa: S307 - whitelisted AST above


def parse_obs(out: str) -> tuple[object, str | None]:
    if out.startswith("EXC "):
        return None, out[4:].split(":", 1)[0]
    try:
        return json.loads(out[4:]), None
    except json.JSONDecodeError:
        return out[4:], None  # truncated by the harness; keep the raw text


def probe_sources(script: str) -> dict[str, str]:
    try:
        tree = ast.parse(script)
    except SyntaxError:  # a module the host cannot parse produced no observations either
        return {}
    return {n.name: ast.get_source_segment(script, n) for n in tree.body
            if isinstance(n, ast.FunctionDef) and n.name.startswith("probe_")}


def load_probes(pd: Path) -> tuple[list[str], dict, dict, dict]:
    """Stable varying probes on the balanced pool, candidate rows, base observations, probe sources."""
    b1, b2 = json.loads((pd / "base.json").read_text())
    rows = {r["cid"]: r for r in map(json.loads, (pd / "cands.jsonl").open())}
    stable = [p for p, o in b1.get("obs", {}).items() if b2.get("obs", {}).get(p, {}).get("out") == o["out"]]
    pool = [c for c in BALANCED if c in rows]
    varying = [p for p in stable if len({signature(rows[c], p) for c in pool}) > 1]
    return varying, rows, b1.get("obs", {}), probe_sources((pd / "probe_m4.py").read_text())


def _json(out: str) -> dict:
    try:
        return json.loads(re.search(r"\{.*\}", out, re.S).group(0))
    except (AttributeError, json.JSONDecodeError):
        return {}


def query(inst: dict, ledger: str, pid: str, tag: str, source: str, base: str, outputs: list[str],
          checker_only: bool = False) -> dict:
    task = v1_task.instruction_text(inst)
    msg = BLIND.format(task=task, ledger=ledger, source=source, base=base[:1500])
    samples = [] if checker_only else [
        _json(rp._call_llm([{"role": "user", "content": msg}], temperature=0.5, max_tokens=500))
        for _ in range(N_SAMPLES)]
    letters = {out: chr(65 + i) if i < 26 else f"Z{i}" for i, out in enumerate(outputs)}
    shown = "\n".join(f"{letters[o]}: {o[:800]}" for o in outputs)
    chk = _json(rp._call_llm([{"role": "user", "content": CHECKER.format(task=task, ledger=ledger, source=source,
                                                                         outputs=shown)}],
                             temperature=0.0, max_tokens=200))
    acc = set(chk.get("acceptable") or [])
    return {"probe": pid, "tag": tag, "samples": samples, "checker_ok": [o for o in outputs if letters[o] in acc]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--checker-only", action="store_true", help="M4 v2: no blind oracle samples")
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    done = {(r["instance_id"], r["probe"]) for r in map(json.loads, out.open())} if out.exists() else set()
    jobs = []
    for t in json.loads(Path(a.tasks).read_text()):
        pd = run / "tasks" / t / "probes"
        varying, rows, base, sources = load_probes(pd)
        inst = v1_task.load_task(t)
        ledger = "\n".join(f"- {o['id']}: {o['text']}" for o in gen_repro._obligations(inst["requirements"])) or "(none)"
        for p in varying:
            if (t, p) in done or base[p]["tag"] == "PRESERVE" and base[p]["out"].startswith("RET "):
                continue
            outs = sorted({rows[c]["obs"][p]["out"] for c in BALANCED if c in rows and p in rows[c].get("obs", {})})
            jobs.append((t, inst, ledger, p, base[p]["tag"], sources.get(p, ""), base[p]["out"], outs))
    print(f"{len(jobs)} probes to query", flush=True)
    rp._reset_token_usage()

    def go(job):
        t, inst, ledger, p, tag, src, b, outs = job
        return {"instance_id": t, **query(inst, ledger, p, tag, src, b, outs, a.checker_only)}
    with ThreadPoolExecutor(a.workers) as ex, out.open("a") as fh:
        for row in ex.map(go, jobs):
            fh.write(json.dumps(row) + "\n"); fh.flush()
    spend_path = run / "spend_dev_oracle.json"  # counted in the global $35 cap
    u = rp._TOKEN_USAGE
    prev = json.loads(spend_path.read_text()) if spend_path.exists() else {"prompt": 0, "completion": 0}
    tot = {"prompt": prev["prompt"] + u["prompt_tokens"], "completion": prev["completion"] + u["completion_tokens"]}
    tot["usd"] = round(tot["prompt"] * 0.40e-6 + tot["completion"] * 1.20e-6, 4)
    spend_path.write_text(json.dumps(tot)); print("spend:", tot)


if __name__ == "__main__":
    main()
