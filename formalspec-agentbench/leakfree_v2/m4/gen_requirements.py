"""Generate a requirement ledger and interface text for Verified tasks (plan: formalspec-paper/experiments/m7_genreq_verified/PLAN.md).

The LLM sees only the problem statement and read-only tools over the base commit (no .git, no tests run, no patches).
Usage: python3 m4/gen_requirements.py <task list json> <out json> --cap-usd 3 [--parallel 6]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402

if os.environ.get("GENREQ_PRO") != "1":  # supplementary 1: Pro tasks keep v1_task (official text not shown to the model)
    verified_task.install()
import run_pipeline as rp  # noqa: E402
import testgrad as tg  # noqa: E402
import v1_task  # noqa: E402

MAX_CALLS = 10
SYSTEM = """You write the requirement specification for a software change request, in the style of SWE-bench Pro task
requirements. You can inspect the repository at the commit before the change with list_dir, read_file and grep.

Write requirements that a reviewer could check a candidate patch against:
- each requirement is one bullet stating observable behavior after the change ("`func` in `path` should ... when ...");
- name the functions, classes, files and exact values/messages the issue implies, after checking them in the code;
- include behavior that must be preserved (existing cases that must keep working);
- do not propose an implementation, and do not invent behavior the issue does not imply.
Also list new public interfaces the change needs (name, path, inputs, output), or write "None".
Inspect the relevant code first (at most {n} tool calls), then call submit_requirements."""

SUBMIT = {"type": "function", "function": {"name": "submit_requirements", "description": "Submit the specification.",
          "parameters": {"type": "object", "properties": {
              "requirements": {"type": "array", "items": {"type": "string"}},
              "interface": {"type": "string"}}, "required": ["requirements", "interface"]}}}


def generate(client, budget, t: str) -> dict:
    inst = v1_task.load_task(t)
    root = rp._clone_at(inst["repo"], inst["base_commit"])
    shutil.rmtree(root / ".git", ignore_errors=True)
    try:
        msgs = [{"role": "system", "content": SYSTEM.format(n=MAX_CALLS)},
                {"role": "user", "content": f"# Repository: {inst['repo']}\n\n# Change request\n{inst['problem_statement']}"}]
        tools = tg.TOOLS[:3] + [SUBMIT]
        calls, tok = 0, {"prompt": 0, "completion": 0}
        for _ in range(MAX_CALLS + 4):
            force = "submit_requirements" if calls >= MAX_CALLS else None
            m, u = tg.chat(client, budget, msgs, tools=tools, max_tokens=4000, force=force)
            tok["prompt"] += u.prompt_tokens; tok["completion"] += u.completion_tokens
            tcs = m.tool_calls or []
            if os.environ.get("GENREQ_DEBUG"):
                print("   ", force, [c.function.name for c in tcs], repr((m.content or "")[:80]), flush=True)
            if not tcs:
                msgs += [{"role": "assistant", "content": m.content or ""},
                         {"role": "user", "content": "Call submit_requirements now."}]
                calls = MAX_CALLS; continue
            msgs.append({"role": "assistant", "content": m.content or "", "tool_calls": [
                {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": tg.valid(c.function.arguments)}}
                for c in tcs]})
            for c in tcs:
                if c.function.name == "submit_requirements":
                    v = tg.loads(c.function.arguments) or {}
                    raw = v.get("requirements") or []
                    if isinstance(raw, str):  # GLM-5.1 sometimes sends the list as one bulleted string
                        raw = [re.sub(r"^\s*(?:[-*+] |\d+[.)] )", "", x) for x in raw.splitlines()]
                    reqs = [str(x).strip() for x in raw if str(x).strip()]
                    if reqs:
                        return {"requirements": "\n".join(f"- {r}" for r in reqs),
                                "interface": str(v.get("interface") or "None"), "tool_calls": calls, "tokens": tok}
                    print(f"  [invalid submit] {t}: {(c.function.arguments or '')[:200]!r}", flush=True)
                    msgs.append({"role": "tool", "tool_call_id": c.id, "content": "error: empty or invalid requirements"})
                elif force:  # GLM-5.1 may still emit a read call when only submit is offered
                    msgs.append({"role": "tool", "tool_call_id": c.id,
                                 "content": "error: no more tool calls; call submit_requirements now"})
                else:
                    calls += 1
                    msgs.append({"role": "tool", "tool_call_id": c.id,
                                 "content": tg.tool(root, c.function.name, tg.loads(c.function.arguments) or {})})
        return {"requirements": "", "interface": "", "tool_calls": calls, "tokens": tok, "error": "no submission"}
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--cap-usd", type=float, required=True); ap.add_argument("--parallel", type=int, default=6)
    a = ap.parse_args()
    from openai import OpenAI
    out = Path(a.out)
    res = json.loads(out.read_text()) if out.exists() else {}
    client = OpenAI(api_key=os.environ["QWEN_API_KEY"], base_url=rp._QWEN_BASE_URL)
    budget = tg.Budget(out.with_name("spend_genreq.json"), a.cap_usd)
    lock = threading.Lock()

    def go(t):
        try:
            r = generate(client, budget, t)
        except tg.OverBudget:
            print(f"[over budget] {t}", flush=True); return
        with lock:
            res[t] = r; out.write_text(json.dumps(res, indent=1))
        print(f"[done] {t} reqs {r['requirements'].count(chr(10)) + bool(r['requirements'])} calls {r['tool_calls']} "
              f"${budget.d['usd']:.2f}", flush=True)
    todo = [t for t in json.loads(Path(a.tasks).read_text()) if t not in res or not res[t]["requirements"]]
    with ThreadPoolExecutor(a.parallel) as ex:
        list(ex.map(go, todo))
    print("spend", budget.d)


if __name__ == "__main__":
    main()
