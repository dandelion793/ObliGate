"""Group review with probe evidence on dev (plan: formalspec-paper/experiments/m4_groupreview/PLAN.md).

Usage: python3 m4/group_review.py <m4 run dir> <task list json> <out dir> <model> --arms J55,G0,G1 --cap-usd 5 [--tasks-limit N]
Output: <out dir>/<arm>.jsonl, one row per call. Stops before a call once --cap-usd is reached.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openai import OpenAI

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import gen_repro  # noqa: E402
import run_pipeline as rp  # noqa: E402
import v1_task  # noqa: E402
from driver import sample_candidates  # noqa: E402
from eval import BALANCED  # noqa: E402
from llm_judge import PROMPT as SINGLE, source_diff  # noqa: E402
from oracle import load_probes  # noqa: E402

PRICES = {"gpt": (5e-6, 30e-6), "qwen": (0.40e-6, 1.20e-6)}  # USD per token: input, output
ROUNDS, SIZE, MAX_PROBES, OUT_CHARS, SRC_CHARS = 2, 4, 15, 400, 800
GROUP = """You are reviewing {n} candidate patches for one software change request. They were written independently, and any
number of them may be correct, including none or all. Compare them: use what one patch does to notice what another misses,
but judge each patch against the change request, not against the other patches or the majority.

# Change request
{task}

# Requirement ledger
{ledger}

{patches}
{evidence}
For each patch, estimate the probability (0-100) that it fully and correctly implements the change request, including not
breaking existing behavior. Reply with JSON only:
{{"patches": {{"A": {{"p_correct": <0-100>, "reason": "<one sentence>"}}, ...}}}}"""
EVIDENCE = """# Observed behavior
Each probe below ran one scenario on the original code and on each patch, and the patches did not all behave the same.
A difference does not by itself mean that a patch is wrong: the change request may not decide it, and a probe may misuse the API.

"""


def clip(s, n):
    return s if len(s) <= n else s[:n] + " ... [truncated]"


def task_context(t, run):
    inst = v1_task.load_task(t)
    ob = gen_repro._obligations(inst["requirements"])
    ledger = "\n".join(f"- {o['id']}: {o['text']}" for o in ob) or "(no explicit requirements)"
    varying, rows, base, src = load_probes(run / "tasks" / t / "probes")
    patches = {c["cid"]: c["patch"] for c in sample_candidates(t, run)}
    bal = [c for c in BALANCED if c in rows and c in patches]
    return {"task": v1_task.instruction_text(inst), "ledger": ledger, "varying": varying, "rows": rows, "base": base,
            "src": src, "patches": patches, "bal": bal}


def evidence_text(ctx, letters):
    blocks = []
    for p in ctx["varying"]:
        outs = {}
        for c, L in letters.items():
            r = ctx["rows"][c]
            outs[L] = r["obs"][p]["out"] if r["status"] == "OK" and p in r.get("obs", {}) else None
        if len({o for o in outs.values() if o is not None}) < 2:
            continue
        lines = "\n".join(f"Patch {L}: {clip(o, OUT_CHARS) if o is not None else '(no output)'}" for L, o in sorted(outs.items()))
        blocks.append(f"## {p}\n```python\n{clip(ctx['src'].get(p, ''), SRC_CHARS)}\n```\n"
                      f"Original code: {clip(ctx['base'][p]['out'], OUT_CHARS)}\n{lines}\n")
    return (EVIDENCE + "\n".join(blocks[:MAX_PROBES]) + "\n") if blocks else ""


def jobs_for(arm, t, ctx):
    if arm == "J55":
        return [(arm, t, 0, {c: "A"}, SINGLE.format(task=ctx["task"], ledger=ctx["ledger"], diff=source_diff(ctx["patches"][c])))
                for c in ctx["bal"]]
    out = []
    for r in range(ROUNDS):
        order = ctx["bal"][:]
        random.Random(f"{t}-group-{r}").shuffle(order)
        for i in range(0, len(order), SIZE):
            g = order[i:i + SIZE]
            letters = {c: "ABCD"[j] for j, c in enumerate(g)}
            body = "\n".join(f"# Patch {L}\n```diff\n{source_diff(ctx['patches'][c])}\n```\n" for c, L in letters.items())
            ev = evidence_text(ctx, letters) if arm == "G1" else ""
            out.append((arm, t, r, letters, GROUP.format(n=len(g), task=ctx["task"], ledger=ctx["ledger"], patches=body, evidence=ev)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks"); ap.add_argument("out"); ap.add_argument("model")
    ap.add_argument("--arms", default="J55,G0,G1"); ap.add_argument("--cap-usd", type=float, required=True)
    ap.add_argument("--tasks-limit", type=int); ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    tasks = json.loads(Path(a.tasks).read_text())[:a.tasks_limit]
    arms = a.arms.split(",")
    usd_in, usd_out = PRICES["gpt" if a.model.startswith("gpt") else "qwen"]
    done, usd = set(), 0.0
    for arm in arms:
        f = out / f"{arm}.jsonl"
        for r in map(json.loads, f.open()) if f.exists() else []:
            done.add((arm, r["instance_id"], r["round"], tuple(sorted(r["letters"]))))
    for f in out.glob("*.jsonl"):
        for r in map(json.loads, f.open()):
            usd += r["input_tokens"] * usd_in + r["output_tokens"] * usd_out
    jobs = []
    for t in tasks:
        ctx = task_context(t, run)
        for arm in arms:
            jobs += [j for j in jobs_for(arm, t, ctx) if (arm, t, j[2], tuple(sorted(j[3]))) not in done]
    print(f"{len(jobs)} calls to make; already spent ${usd:.2f}", flush=True)
    if a.dry_run:
        print(jobs[-1][4][:6000]); print("letters", jobs[-1][3]); return
    if a.model.startswith("gpt"):
        client = OpenAI(timeout=900, max_retries=3)
    else:
        client = OpenAI(api_key=os.environ["QWEN_API_KEY"], base_url=rp._QWEN_BASE_URL, timeout=600, max_retries=3)

    def call(msg):
        if a.model.startswith("gpt"):
            x = client.responses.create(model=a.model, input=msg, reasoning={"effort": "medium"}, store=False)
            return x.output_text, x.model, x.usage.input_tokens, x.usage.output_tokens
        x = client.chat.completions.create(model=a.model, messages=[{"role": "user", "content": msg}], temperature=0.0, max_tokens=1500)
        return x.choices[0].message.content, x.model, x.usage.prompt_tokens, x.usage.completion_tokens
    lock, state = threading.Lock(), {"usd": usd, "stopped": False}

    def one(job):
        arm, t, r, letters, msg = job
        with lock:
            if state["usd"] >= a.cap_usd:
                state["stopped"] = True
                return
        text, served, n_in, n_out = call(msg)
        m = re.search(r"\{.*\}", text, re.S)
        try:
            j = json.loads(m.group(0))
        except (AttributeError, json.JSONDecodeError):
            j = {}
        row = {"instance_id": t, "round": r, "letters": letters, "reply": j, "served_by": served,
               "input_tokens": n_in, "output_tokens": n_out}
        with lock:
            state["usd"] += n_in * usd_in + n_out * usd_out
            with (out / f"{arm}.jsonl").open("a") as fh:
                fh.write(json.dumps(row) + "\n")
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(one, jobs))
    print(f"spent ${state['usd']:.2f}; stopped by cap: {state['stopped']}", flush=True)


if __name__ == "__main__":
    main()
