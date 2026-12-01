"""Experiment B: RELATIONAL (metamorphic relation) pilot (plan: obligate_experiments/PLAN_relational.md).

Usage: python3 m4/relational.py <verified|pro> <out dir> [--workers 4]
Steps per sampled task: generate (Qwen-Plus) -> execute on base + candidates -> two support judges. Resumable.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
X = Path("/ARTIFACT/formalspec-paper/experiments")
SEED = "obligate-relational-20261112|"

PROMPT = """You write METAMORPHIC RELATIONS for the change request below: relations between two executions of the
project (a source input and a follow-up input) that the change request itself states must hold, so that an
implementation can be checked without knowing its exact expected output.

# Change request (verbatim)
{request}

# Where named identifiers are defined at the current commit
{locs}

# Relevant source (current, unchanged code)
{sources}

Rules:
- Propose AT MOST 3 relations. Only relations the change request states or directly implies by its own words
  (e.g. "A and B should give the same result", "doing X twice should be the same as once", "the order of Y must not
  matter", "the result for an input of type P should equal the result for the equivalent input of type Q").
  Never infer a relation from an API name or from what similar libraries do. If the request states none, return
  no relations.
- For each relation give "support": "explicit" if a sentence of the request states it, "inferred" otherwise, and
  copy the sentence(s) verbatim in "quote" (empty if inferred).
- For each relation write a Python function `probe_mr<k>_<short_name>()` (no arguments) that builds at most 2 input
  pairs through the project's public entry points, runs the source and follow-up executions, and RETURNS
  {{"applicable": <bool: whether the relation's precondition held for the inputs>, "holds": [<bool per pair>]}}.
  Do not catch exceptions. Import project names inside the function. Deterministic; standard library and the
  project's own modules only; no mocks; no private names; never inspect source code.
Reply with exactly two blocks and nothing else:
1. A ```json block: a list with one object per relation, {{"function": "probe_mr1_x", "type": "...", "quote": "...",
   "quote_location": "...", "support": "explicit|inferred", "precondition": "...", "source_input": "...",
   "followup_input": "...", "assertion": "..."}}. Use [] if the request states no relation.
2. A ```python block with exactly the functions named in the list (empty if the list is empty)."""

JUDGE = """Below is a change request and a relation between two executions that someone claims the change request
states. Decide only from the change request's own words whether it EXPLICITLY states (or unambiguously requires)
this relation. A relation that is merely plausible, conventional, or suggested by an API name is NOT explicit.

# Change request (verbatim)
{request}

# Claimed relation
type: {type}
quote: {quote}
precondition: {precondition}
source input: {source_input}
follow-up input: {followup_input}
assertion: {assertion}

Reply with JSON only: {{"explicit": true|false, "reason": "..."}}"""


def sample(ids):
    return sorted(ids, key=lambda t: hashlib.sha256((SEED + t).encode()).hexdigest())[:10]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset", choices=["verified", "pro"]); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.dataset == "verified":
        import verified_task
        verified_task.install()
        ids = json.load(open("/ARTIFACT/datasets/testgrad_setting/contested.json"))
        run = X / "v3_dev/run_generic"
    else:
        ids = json.load(open(X / "m4_decisive/test_done.json"))
        run = X / "m4_decisive/run"
    import driver
    import probes as P
    import run_pipeline as rp
    import v1_task
    from checker_v3 import quote_ok
    from eval import BALANCED
    from oracle import _json

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    tasks = sample(ids)
    (out / f"sample_{a.dataset}.json").write_text(json.dumps(tasks, indent=1))
    rp._reset_token_usage()
    for t in tasks:
        td = out / t; td.mkdir(exist_ok=True)
        inst = v1_task.load_task(t)
        request = inst["problem_statement"].strip() if a.dataset == "verified" else v1_task.instruction_text(inst)
        # 1. generation
        if not (td / "proposal.json").exists():
            g = json.loads((run / "tasks" / t / "A4" / "repro.json").read_text())
            repo = rp._clone_at(inst["repo"], inst["base_commit"])
            try:
                read = lambda p: "\n".join((repo / p).read_text(errors="replace").splitlines()[:400]) if (repo / p).is_file() else "(missing)"
                sources = "\n\n".join(f"### {p}\n```python\n{read(p)}\n```" for p in (g.get("context") or {}).get("source_files", [])[:4])
            finally:
                subprocess.run(["rm", "-rf", str(repo)])
            msg = PROMPT.format(request=request, locs="\n".join(g.get("symbol_locations") or []) or "(none found)", sources=sources)
            raw = rp._call_llm([{"role": "user", "content": msg}], temperature=0.2, max_tokens=5000) or ""
            m = re.search(r"```python\s*(.*?)```", raw, re.S)
            code = (m.group(1) if m else "").strip()
            mj = re.search(r"```json\s*(.*?)```", raw, re.S)
            fns = re.findall(r"^def (probe_mr\w+)\(", code, re.M)
            try:
                meta = json.loads(mj.group(1)) if mj else []
                rel = {o["function"]: o for o in meta if isinstance(o, dict) and o.get("function") in fns}
            except Exception as e:
                rel = {"_parse_error": str(e)}
            (td / "raw_reply.txt").write_text(raw)
            for k, v in rel.items():
                if isinstance(v, dict):
                    v["quote_ok"] = quote_ok([v.get("quote", "")], request) if v.get("quote") else False
            (td / "mr_module.py").write_text(code)
            (td / "proposal.json").write_text(json.dumps({"task": t, "dataset": a.dataset, "relations": rel,
                                                         "functions": fns}, indent=1))
            print(f"[gen] {t} relations {len(rel)}", flush=True)
        prop = json.loads((td / "proposal.json").read_text())
        rel = {k: v for k, v in prop["relations"].items() if isinstance(v, dict)}
        # 2. execution on base + candidates
        if rel and not (td / "exec.json").exists():
            cands = {c["cid"]: c for c in driver.sample_candidates(t, run) if a.dataset == "verified" or c["cid"] in BALANCED}
            jobs = {"base": "", **{cid: c["patch"] for cid, c in cands.items()}}
            script = (td / "mr_module.py").read_text() + "\n" + P.HARNESS
            img = inst["docker_image"]
            had = subprocess.run(["docker", "image", "inspect", img], capture_output=True).returncode == 0
            names = list(jobs); chunks = [names[i::a.workers] for i in range(min(a.workers, len(names)))]
            with ThreadPoolExecutor(len(chunks)) as ex:
                parts = list(ex.map(lambda ch: P.run_probes(inst, {n: jobs[n] for n in ch}, script), chunks))
            res = {k: v for p in parts for k, v in p.items()}
            labels = {cid: c["label"] for cid, c in cands.items()}
            (td / "exec.json").write_text(json.dumps({"results": res, "labels": labels}))
            if not had:
                subprocess.run(["docker", "rmi", img], capture_output=True)
            print(f"[exec] {t} runs {len(res)}", flush=True)
        # 3. support judges (only for relations with a verbatim quote)
        if rel and not (td / "judges.json").exists():
            os.environ["LLM_THINKING"] = "off"
            J = {}
            for k, v in rel.items():
                if not v.get("quote_ok"):
                    J[k] = {"skipped": "quote not verbatim"}; continue
                msg = JUDGE.format(request=request, **{f: v.get(f, "") for f in ("type", "quote", "precondition", "source_input", "followup_input", "assertion")})
                J[k] = {m: _json(rp._call_llm([{"role": "user", "content": msg}], model=m, temperature=0.0, max_tokens=400) or "")
                        for m in ("qwen-plus", "glm-5.1")}
            os.environ.pop("LLM_THINKING", None)
            (td / "judges.json").write_text(json.dumps(J, indent=1))
            print(f"[judge] {t}", flush=True)
    u = rp._TOKEN_USAGE
    print("tokens:", {"prompt": u["prompt_tokens"], "completion": u["completion_tokens"]})


if __name__ == "__main__":
    main()
