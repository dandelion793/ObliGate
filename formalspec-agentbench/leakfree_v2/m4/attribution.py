"""Checker error attribution (plan: obligate_experiments/PLAN_attribution.md).
Usage: VERIFIED=1 python3 m4/attribution.py <out dir> [--workers 6]   (resumable; then --report)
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
import run_pipeline as rp  # noqa: E402
from driver import sample_candidates  # noqa: E402
from oracle import _json, load_probes  # noqa: E402
from probes_v3 import TEST_PATH  # noqa: E402
from v3_eval import CONTESTED, rows_by_task, verdicts  # noqa: E402

D = Path("/ARTIFACT/formalspec-paper/experiments/v3_dev")
E = Path("/ARTIFACT/formalspec-paper/experiments/obligate_experiments/efcs")
CATS = ["Execution Artifact", "Irrelevant Difference", "Specification Gap", "Incorrect Interpretation", "Other"]

PROMPT = """A checker compared the results of several candidate patches on a probe and decided which results the change
request allows. Its decision was WRONG: it rejected at least one candidate that is known to be correct (it passes the
project's hidden tests). Classify the main reason, using these categories in this precedence order (pick the first
that applies):
1. "Execution Artifact": the differing results come from the environment, the harness or the probe itself, not from
   the patches' intended behaviour (e.g. settings not configured, import/attribute/type errors caused by the probe's
   own misuse, timeouts, nondeterminism, formatting of object reprs/addresses).
2. "Irrelevant Difference": the results differ on behaviour that the change request does not ask to change and that
   is not needed to satisfy it.
3. "Specification Gap": the difference is relevant to the issue, but the change request does not contain enough
   information to say which result is right (both are compatible with its text).
4. "Incorrect Interpretation": the change request does determine which result is right, and the checker chose wrongly.
5. "Other": none of the above / cannot tell.

# Change request (verbatim)
{request}

# Probe
```python
{source}
```

# Result on the code before the change
{base}

# Distinct results on the candidates
{groups}

# Candidate diffs (test files omitted, truncated)
{diffs}

Reply with JSON only: {{"category": "<one of the five names>", "reason": "<one or two sentences>"}}"""


def strip_tests(p: str) -> str:
    files = re.split(r"(?m)^(?=diff --git )", p)
    keep = [f for f in files if f.strip() and not TEST_PATH.search((re.match(r"diff --git a/(\S+)", f) or [None, ""])[1])]
    return "".join(keep).strip() or "(no change outside tests)"


def items():
    src = {"Original": (D / "run_generic", D / "oracle_generic.jsonl", CONTESTED),
           "S4": (D / "run_diff", D / "oracle_diff.jsonl", CONTESTED),
           "EFCS_B2": (E / "run_B2", E / "oracle_B2.jsonl", json.load(open(E / "tasks.json"))),
           "EFCS_B1": (E / "run_B1", E / "oracle_B1.jsonl", json.load(open(E / "tasks.json")))}
    out = []
    for name, (run, oj, ts) in src.items():
        q = rows_by_task(oj, False)
        for t in ts:
            pd = run / "tasks" / t / "probes"
            varying, rows, base, ver = verdicts(pd, q.get(t, {}), 0)
            _, _, _, sources = load_probes(pd)
            patches = {c["cid"]: c["patch"] for c in sample_candidates(t, run)}
            for p, (acc, kind) in ver.items():
                o = {c: rows[c]["obs"][p]["out"] for c in rows if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                good = {c: x in acc for c, x in o.items()}
                if len(set(good.values())) < 2 or not any(rows[c]["label"] and not good[c] for c in good):
                    continue
                S = sorted(o); L = {c: chr(65 + i) for i, c in enumerate(S)}
                groups = []
                for x in sorted(set(o.values())):
                    cs = [c for c in S if o[c] == x]
                    groups.append(f"- Result: {x[:700]}\n  produced by candidates {', '.join(L[c] for c in cs)}; "
                                  f"known correct among them: {', '.join(L[c] for c in cs if rows[c]['label']) or 'none'}; "
                                  f"checker {'ACCEPTED' if x in acc else 'REJECTED'} this result")
                diffs = "\n".join(f"## Candidate {L[c]}\n```diff\n{strip_tests(patches.get(c, ''))[:1500]}\n```" for c in S)
                out.append({"id": f"{name}|{t}|{p}", "source": name, "task": t, "probe": p, "kind": kind,
                            "msg": PROMPT.format(request=verified_task._rows()[t]["problem_statement"].strip()[:6000],
                                                 source=(sources.get(p) or "")[:4000], base=base[p]["out"][:700],
                                                 groups="\n".join(groups), diffs=diffs)})
    return out


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 3), round((c + h) / d, 3)]


def norm(c):
    c = (c or "").lower()
    for k in CATS:
        if k.lower().split()[0] in c:
            return k
    return "Other"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    f = out / "attribution.jsonl"
    if not a.report:
        its = items()
        done = {json.loads(l)["id"] for l in f.open()} if f.exists() else set()
        todo = [x for x in its if x["id"] not in done]
        print(f"{len(its)} decisions, {len(todo)} to classify", flush=True)
        os.environ["LLM_THINKING"] = "off"
        rp._reset_token_usage()

        def go(x):
            r = {}
            for m in ("qwen-plus", "glm-5.1"):
                j = _json(rp._call_llm([{"role": "user", "content": x["msg"]}], model=m, temperature=0.0, max_tokens=300) or "")
                r[m] = {"category": norm(j.get("category")), "reason": j.get("reason")}
            return {k: x[k] for k in ("id", "source", "task", "probe", "kind")} | r
        with ThreadPoolExecutor(a.workers) as ex, f.open("a") as fh:
            for row in ex.map(go, todo):
                fh.write(json.dumps(row) + "\n"); fh.flush()
        print("tokens", dict(rp._TOKEN_USAGE))
    rows = [json.loads(l) for l in f.open()]
    rep = {}
    for s in ("Original", "S4", "EFCS_B2", "EFCS_B1", "Original+S4", "EFCS (B1+B2)"):
        R = [r for r in rows if r["source"] == s or (s == "Original+S4" and r["source"] in ("Original", "S4"))
             or (s == "EFCS (B1+B2)" and r["source"].startswith("EFCS"))]
        agree = [r for r in R if r["qwen-plus"]["category"] == r["glm-5.1"]["category"]]
        n = len(agree)
        rep[s] = {"decisions": len(R), "agreed": n, "unresolved": len(R) - n,
                  "agreed_by_category": {c: {"k": sum(r["qwen-plus"]["category"] == c for r in agree), "share": round(sum(r["qwen-plus"]["category"] == c for r in agree) / max(n, 1), 3),
                                             "wilson95": wilson(sum(r["qwen-plus"]["category"] == c for r in agree), n)} for c in CATS},
                  "qwen_marginal": {c: sum(r["qwen-plus"]["category"] == c for r in R) for c in CATS},
                  "glm_marginal": {c: sum(r["glm-5.1"]["category"] == c for r in R) for c in CATS}}
    # Cohen's kappa over all
    N = len(rows); po = sum(r["qwen-plus"]["category"] == r["glm-5.1"]["category"] for r in rows) / max(N, 1)
    pe = sum((sum(r["qwen-plus"]["category"] == c for r in rows) / N) * (sum(r["glm-5.1"]["category"] == c for r in rows) / N) for c in CATS) if N else 0
    rep["cohen_kappa"] = round((po - pe) / (1 - pe), 3) if pe < 1 else None
    rep["raw_agreement"] = round(po, 3)
    pres = [r for r in rows if r["kind"] == "preserve"]
    rep["automatic_PRESERVE_decisions"] = {"n": len(pres), "agreed_by_category": {c: sum(r["qwen-plus"]["category"] == r["glm-5.1"]["category"] == c for r in pres) for c in CATS}}
    (out / "attribution_summary.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
