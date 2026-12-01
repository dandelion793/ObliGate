"""Label-blind checker error attribution (plan: obligate_experiments/PLAN_attribution_blind.md).
Usage: VERIFIED=1 python3 m4/attribution_blind.py <out dir> [--workers 3] [--report]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
import run_pipeline as rp  # noqa: E402
from attribution import D, E, strip_tests, wilson  # noqa: E402
from driver import sample_candidates  # noqa: E402
from oracle import _json, load_probes  # noqa: E402
from v3_eval import CONTESTED, rows_by_task, verdicts  # noqa: E402

CATS = ["Execution Artifact", "Irrelevant Difference", "Specification Gap", "Specification-Test Conflict",
        "Incorrect Interpretation", "Unparsed"]

PROMPT = """Several candidate patches for the change request below were run on a probe and gave different results.
Answer three questions from the change request's own text. You are not told which patch is correct.

# Change request (verbatim)
{request}

# Probe
```python
{source}
```

# Result on the code before the change
{base}

# Distinct results on the candidates (random order)
{results}

# Candidate diffs (test files omitted, truncated; not linked to the results above)
{diffs}

Q1 "artifact": do these results differ because of the environment, the test harness or the probe's own misuse
   (e.g. settings not configured, wrong import or call, timeouts, nondeterministic or address-like output) rather
   than because the patches behave differently? true/false
Q2 "relevant": is the property on which the results differ something the change request asks about or needs in
   order to be satisfied? true/false
Q3 "determined": does the change request's text determine which of these results are acceptable? true/false;
   if true, "acceptable": the labels (e.g. ["R1"]) of the acceptable results, else [].
Reply with JSON only: {{"artifact": true|false, "relevant": true|false, "determined": true|false, "acceptable": [...], "reason": "..."}}"""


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
            patches = [strip_tests(c["patch"]) for c in sample_candidates(t, run)]
            for p, (acc, kind) in ver.items():
                o = {c: rows[c]["obs"][p]["out"] for c in rows if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
                good = {c: x in acc for c, x in o.items()}
                if len(set(good.values())) < 2 or not any(rows[c]["label"] and not good[c] for c in good):
                    continue
                res = sorted(set(o.values())); random.Random(f"{t}-{p}-blind").shuffle(res)
                lab = {x: f"R{i + 1}" for i, x in enumerate(res)}
                correct = sorted({lab[o[c]] for c in o if rows[c]["label"]})
                only_wrong = sorted({lab[x] for x in res if not any(rows[c]["label"] and o[c] == x for c in o)})
                ds = patches[:]; random.Random(f"{t}-diffs").shuffle(ds)
                msg = PROMPT.format(request=verified_task._rows()[t]["problem_statement"].strip()[:6000],
                                    source=(sources.get(p) or "")[:4000], base=base[p]["out"][:700],
                                    results="\n".join(f"{lab[x]}: {x[:700]}" for x in res),
                                    diffs="\n".join(f"## Patch {i + 1}\n```diff\n{d[:1500]}\n```" for i, d in enumerate(ds)))
                out.append({"id": f"{name}|{t}|{p}", "source": name, "task": t, "probe": p, "kind": kind,
                            "correct": correct, "only_wrong": only_wrong, "msg": msg})
    return out


def category(j, it):
    if not j:
        return "Unparsed"
    if j.get("artifact") is True:
        return "Execution Artifact"
    if j.get("relevant") is False:
        return "Irrelevant Difference"
    if not j.get("determined"):
        return "Specification Gap"
    acc = set(map(str, j.get("acceptable") or []))
    if set(it["correct"]) <= acc and not (acc & set(it["only_wrong"])):
        return "Incorrect Interpretation"
    return "Specification-Test Conflict"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    f = out / "attribution_blind.jsonl"
    its = {x["id"]: x for x in items()}
    if not a.report:
        done = {json.loads(l)["id"] for l in f.open()} if f.exists() else set()
        todo = [x for x in its.values() if x["id"] not in done]
        print(f"{len(its)} decisions, {len(todo)} to classify", flush=True)
        os.environ["LLM_THINKING"] = "off"; rp._reset_token_usage()

        def go(x):
            r = {k: x[k] for k in ("id", "source", "task", "probe", "kind", "correct", "only_wrong")}
            for m in ("qwen-plus", "glm-5.1"):
                r[m] = _json(rp._call_llm([{"role": "user", "content": x["msg"]}], model=m, temperature=0.0, max_tokens=400) or "")
            return r
        with ThreadPoolExecutor(a.workers) as ex, f.open("a") as fh:
            for row in ex.map(go, todo):
                fh.write(json.dumps(row) + "\n"); fh.flush()
        print("tokens", dict(rp._TOKEN_USAGE))
    rows = [json.loads(l) for l in f.open()]
    for r in rows:
        r["cat_q"] = category(r["qwen-plus"], r); r["cat_g"] = category(r["glm-5.1"], r)
    rep = {}
    groups = {"Original": ["Original"], "S4": ["S4"], "EFCS_B2": ["EFCS_B2"], "EFCS_B1": ["EFCS_B1"],
              "Original+S4": ["Original", "S4"], "EFCS (B1+B2)": ["EFCS_B1", "EFCS_B2"], "ALL": ["Original", "S4", "EFCS_B1", "EFCS_B2"]}
    for g, ss in groups.items():
        R = [r for r in rows if r["source"] in ss]; A = [r for r in R if r["cat_q"] == r["cat_g"]]; n = len(A)
        rep[g] = {"decisions": len(R), "agreed": n, "unresolved": len(R) - n,
                  "agreed": {c: {"k": sum(r["cat_q"] == c for r in A), "share": round(sum(r["cat_q"] == c for r in A) / max(n, 1), 3),
                                 "wilson95": wilson(sum(r["cat_q"] == c for r in A), n)} for c in CATS},
                  "n_agreed": n,
                  "qwen": {c: sum(r["cat_q"] == c for r in R) for c in CATS},
                  "glm": {c: sum(r["cat_g"] == c for r in R) for c in CATS},
                  "determined_rate": {"qwen": round(sum(bool((r["qwen-plus"] or {}).get("determined")) for r in R) / max(len(R), 1), 3),
                                      "glm": round(sum(bool((r["glm-5.1"] or {}).get("determined")) for r in R) / max(len(R), 1), 3)}}
    N = len(rows); po = sum(r["cat_q"] == r["cat_g"] for r in rows) / max(N, 1)
    pe = sum((sum(r["cat_q"] == c for r in rows) / N) * (sum(r["cat_g"] == c for r in rows) / N) for c in CATS) if N else 0
    rep["raw_agreement"] = round(po, 3); rep["cohen_kappa"] = round((po - pe) / (1 - pe), 3) if pe < 1 else None
    (out / "attribution_blind_summary.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
