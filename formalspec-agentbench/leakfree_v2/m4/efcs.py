"""EFCS pilot: B2 feedback-guided input revision and B1 budget-matched S4 probes (plan: obligate_experiments/PLAN_efcs.md).

Usage: VERIFIED=1 M7_REQUIREMENTS=... python3 m4/efcs.py <efcs20.json> <out dir> [--lane i --lanes n]
Per task (resumable): B2 search (<= 3 seeds x 2 rounds, traced runs on the 4 candidates) -> B1 S4 generations until the
task's B2 token use is matched (max 4 calls) -> both arms' new probes run untraced on base x2 + candidates
(probes.process) into <out>/run_B2 and <out>/run_B1, ready for the v2 checker.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
import probes as P  # noqa: E402
import probes_v3 as V  # noqa: E402
import run_pipeline as rp  # noqa: E402
import v1_task  # noqa: E402
from diag_a import outcome  # noqa: E402
from driver import sample_candidates  # noqa: E402
from probe_trace import changed_lines, traced_script  # noqa: E402

DEV = Path("/ARTIFACT/formalspec-paper/experiments/v3_dev")
MARK = "# ---- harness (appended by m4/probes.py) ----"

REVISE = """Several candidate patches for the change request below were applied to the repository. A probe (below) was
run on each of them. It executed code that the patches changed, but every candidate gave the SAME observable result,
so the probe cannot tell the candidates apart. Revise the probe's INPUT (arguments, data, configuration, call
sequence) so that candidates which implement the change differently would give DIFFERENT observable results.

# Change request (verbatim)
@@REQUEST@@

# Candidate patches (shuffled; nothing is known about which, if any, is correct; test files omitted)
@@DIFFS@@

# Current probe
```python
@@SOURCE@@
```
# Module-level code available to the probe (imports/helpers)
```python
@@PRELUDE@@
```

# Execution feedback
@@FEEDBACK@@

Rules:
- Keep the same scenario and entry points; change inputs so that execution reaches the code where the patches differ
  and the difference becomes visible in the returned value or a raised exception. Use the diffs to find where they
  differ (conditions, boundaries, branches, types, empty/None cases).
- Never assume which patch is correct; just make their behaviour observable. Do not call functions, classes or
  attributes that only some patch introduces; never call private names; never inspect source code; no mocks.
- Return plain data (str/int/float/bool/None/list/dict/tuple); do not catch exceptions. Deterministic only.
- Write ONE self-contained function named `@@NAME@@()` (imports inside the function), keeping the docstring's first
  word (the obligation tag).
Reply with the function in one ```python block and nothing else."""


def split_module(path: Path):
    src = path.read_text().split(MARK)[0]
    tree = ast.parse(src)
    funcs = {n.name: ast.get_source_segment(src, n) for n in tree.body if isinstance(n, ast.FunctionDef)}
    prelude = "\n".join(ast.get_source_segment(src, n) for n in tree.body
                        if not (isinstance(n, ast.FunctionDef) and n.name.startswith("probe_")))
    return funcs, prelude


def letters(iid: str, run: Path):
    """cid -> patch letter as rendered by probes_v3.diffs_block (same shuffle)."""
    import random
    cands = sample_candidates(iid, run)
    order = list(range(len(cands))); random.Random(f"{iid}-s4").shuffle(order)
    patches = [c["patch"] for c in cands]
    shuffled = patches[:]; random.Random(f"{iid}-s4").shuffle(shuffled)
    return {c["cid"]: chr(65 + shuffled.index(c["patch"])) for c in cands}


def run_traced(inst, cands, func_src, prelude, files):
    script = traced_script(prelude + "\n\n" + func_src + "\n" + P.HARNESS, files)
    names = list(cands)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:
        parts = list(ex.map(lambda ch: P.run_probes(inst, {n: cands[n] for n in ch}, script), [names[0::2], names[1::2]]))
    return {k: v for p in parts for k, v in p.items()}


def isolate(units):
    """One module whose units are exec'd separately; a unit that fails to compile or import is skipped."""
    return ("import sys as _efcs_sys\n_EFCS_UNITS = " + repr(list(units)) + "\n"
            "for _efcs_i, _efcs_u in enumerate(_EFCS_UNITS):\n"
            "    try:\n"
            "        exec(compile(_efcs_u, '<unit%d>' % _efcs_i, 'exec'), globals())\n"
            "    except BaseException as _efcs_e:\n"
            "        _efcs_sys.stderr.write('unit %d failed: %s\\n' % (_efcs_i, type(_efcs_e).__name__))\n")


def tokens():
    return rp._TOKEN_USAGE["prompt_tokens"] + rp._TOKEN_USAGE["completion_tokens"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sel"); ap.add_argument("out"); ap.add_argument("--lane", type=int, default=0); ap.add_argument("--lanes", type=int, default=1)
    ap.add_argument("--reassemble", action="store_true", help="amendment 1: rerun final runs with isolated units")
    a = ap.parse_args()
    sel = json.loads(Path(a.sel).read_text())["tasks"]
    out = Path(a.out)
    for arm in ("B1", "B2"):
        r = out / f"run_{arm}"; (r / "candidates").mkdir(parents=True, exist_ok=True)
    for t in sorted(sel)[a.lane::a.lanes]:
        td = out / "search" / t; td.mkdir(parents=True, exist_ok=True)
        inst = v1_task.load_task(t)
        img = inst["docker_image"]
        had = subprocess.run(["docker", "image", "inspect", img], capture_output=True).returncode == 0
        run0 = DEV / "run_generic"
        cl = sample_candidates(t, run0)
        cands = {c["cid"]: c["patch"] for c in cl}
        let = letters(t, run0)
        files = sorted({f for p in cands.values() for f in changed_lines(p)})
        request = inst["problem_statement"].strip()
        diffs = V.diffs_block(t, run0).replace("{{", "{").replace("}}", "}")
        for arm in ("B1", "B2"):
            r = out / f"run_{arm}"
            shutil.copy(run0 / "candidates" / f"{t}.json", r / "candidates" / f"{t}.json")
            (r / "tasks" / t / "A4").mkdir(parents=True, exist_ok=True)
            shutil.copy(run0 / "tasks" / t / "A4" / "repro.json", r / "tasks" / t / "A4" / "repro.json")
        # ---- B2 search
        if not (td / "b2.json").exists():
            rp._reset_token_usage(); attempts = []
            for i, s in enumerate(sel[t]):
                funcs, prelude = split_module(DEV / f"run_{s['set']}" / "tasks" / t / "probes" / "probe_m4.py")
                src = funcs[s["probe"]]
                fb = "\n".join(f"- Patch {let[c]}: result {s['out'][:600]}; changed lines reached: "
                               f"{', '.join(s['reached'].get(c, [])) or 'none'}" for c in sorted(cands, key=lambda c: let[c]))
                for k in (1, 2):
                    name = f"probe_efcs_s{i}_r{k}_" + re.sub(r"^probe_\d*_?", "", s["probe"])[:40]
                    msg = (REVISE.replace("@@REQUEST@@", request).replace("@@DIFFS@@", diffs).replace("@@SOURCE@@", src)
                           .replace("@@PRELUDE@@", prelude[:3000] or "(none)").replace("@@FEEDBACK@@", fb).replace("@@NAME@@", name))
                    raw = rp._call_llm([{"role": "user", "content": msg}], temperature=0.2, max_tokens=2500) or ""
                    m = re.search(r"```python\s*(.*?)```", raw, re.S)
                    new = (m.group(1) if m else raw).strip()
                    res = run_traced(inst, cands, new, prelude, files)
                    outs = {c: (res.get(c, {}).get("obs", {}).get(name) or {}) for c in cands}
                    o = {c: x.get("out") for c, x in outs.items() if x}
                    valid = any(outcome(x, request) in ("RET", "program_exception") for x in o.values())
                    diff = len(o) == len(cands) and len(set(o.values())) > 1
                    reach = {}
                    for c, x in outs.items():
                        lines = set(x.get("trace", [])) if x else set()
                        ch = {f"{f}:{ln}" for f, L in changed_lines(cands[c]).items() for ln in L}
                        reach[c] = sorted(lines & ch)
                    attempts.append({"seed": i, "set": s["set"], "probe": s["probe"], "round": k, "name": name,
                                     "source": new, "prelude_set": s["set"], "outs": o, "valid": valid, "diff": diff,
                                     "reach": reach})
                    if diff:
                        break
                    src = new
                    fb = "\n".join(f"- Patch {let[c]}: result {(o.get(c) or 'no result')[:600]}; changed lines reached: "
                                   f"{', '.join(reach[c]) or 'none'}" for c in sorted(cands, key=lambda c: let[c]))
                    fb += "\nStill no difference between the candidates."
            (td / "b2.json").write_text(json.dumps({"attempts": attempts, "tokens": tokens(), "usage": dict(rp._TOKEN_USAGE)}))
        b2 = json.loads((td / "b2.json").read_text())
        # ---- B1 budget-matched S4 generations
        if not (td / "b1.json").exists():
            rp._reset_token_usage(); mods = []
            g = json.loads((run0 / "tasks" / t / "A4" / "repro.json").read_text())
            P.PROMPT = V.DIFF.replace("@@DIFFS@@", V.diffs_block(t, run0))
            repo = rp._clone_at(inst["repo"], inst["base_commit"])
            try:
                for n in range(4):
                    script = P.generate(inst, g, repo).split(MARK)[0]
                    mods.append(re.sub(r"(?m)^def probe_", f"def probe_b1g{n}_", script))
                    if tokens() >= b2["tokens"]:
                        break
            finally:
                subprocess.run(["rm", "-rf", str(repo)])
            (td / "b1.json").write_text(json.dumps({"modules": mods, "tokens": tokens(), "usage": dict(rp._TOKEN_USAGE)}))
        b1 = json.loads((td / "b1.json").read_text())
        # ---- assemble and run both arms untraced (base x2 + candidates)
        preludes = {}
        for s in ("generic", "diff"):
            preludes[s] = split_module(DEV / f"run_{s}" / "tasks" / t / "probes" / "probe_m4.py")[1]
        # amendment 1: each unit is loaded in isolation, so one broken unit cannot remove the others
        b2mod = isolate([preludes[x["prelude_set"]] + "\n\n" + x["source"] for x in b2["attempts"]])
        b1mod = isolate(b1["modules"])
        for arm, mod in (("B2", b2mod), ("B1", b1mod)):
            pd = out / f"run_{arm}" / "tasks" / t / "probes"; pd.mkdir(parents=True, exist_ok=True)
            if a.reassemble and (pd / "cands.jsonl").exists() and not (pd / "isolated").exists():
                for f in ("cands.jsonl", "base.json"):
                    (pd / f).unlink(missing_ok=True)
                (pd / "isolated").write_text("1")
            if not (pd / "cands.jsonl").exists():
                (pd / P.PROBE_FILE).write_text(mod + "\n" + P.HARNESS)
                (pd / "gen.json").write_text(json.dumps({"attempts": [], "tokens": (b2 if arm == "B2" else b1)["usage"]}))
                P.process(t, out / f"run_{arm}", 2)
        if not had:
            subprocess.run(["docker", "rmi", img], capture_output=True)
        print(f"[done] {t} B2 attempts {len(b2['attempts'])} diff {sum(x['diff'] for x in b2['attempts'])} "
              f"tokens B2 {b2['tokens']} B1 {b1['tokens']} ({len(b1['modules'])} gens)", flush=True)


if __name__ == "__main__":
    main()
