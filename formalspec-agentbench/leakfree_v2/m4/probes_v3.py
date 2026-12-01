"""ObliGate v3 step S1': scenario probes vs the v2 probe prompt (plan: formalspec-paper/experiments/v3_dev/PLAN.md).

Only the probe-generation prompt differs between variants; harness, context, ledger, execution are probes.py's.
For each task the image is pulled once and both variants run, each into its own run directory.
Usage: python3 m4/probes_v3.py <tasks json> --run generic=<dir> --run scenario=<dir> [--workers 2]
Verified: run through m4/verified_main.py-style install (set VERIFIED=1) and M7_REQUIREMENTS for the ledger.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
if os.environ.get("VERIFIED"):
    import verified_task
    verified_task.install()
import probes as P  # noqa: E402
import v1_task  # noqa: E402

GENERIC = P.PROMPT

SCENARIO = """Write behaviour PROBES that replay the scenario of the change request below. A probe observes; it
never asserts. Several different patches will be applied to the repository and every probe is run on each of them,
so that patches which behave differently can be told apart. Probes are also run on the unchanged code.

# Change request
{task}

# Requirement ledger
{ledger}

# Where named identifiers are defined at the current commit
{locs}

# Relevant source (current, unchanged code)
{sources}

Write a Python module with 8-14 functions named `probe_<n>_<short_name>()`, each taking no arguments:
- Each probe replays the change request's OWN scenario as a user would run it. Start from the code example in the
  change request (copy it and adapt it minimally so it runs standalone, e.g. configure settings or build the
  smallest objects it needs). If the request has no code, build the scenario it describes in words.
- Allowed variation: small variants of that scenario that the request itself discusses or clearly implies (another
  value of the same kind, the second example, the case it says already works). Do NOT invent inputs, edge cases or
  situations the request does not talk about.
- Go through the entry points the user calls in the change request (the public classes, functions, commands or
  directives it names). The requirement ledger and the source may name internal functions: do NOT call them unless
  the user calls them in the change request. Never call private names (leading underscore), never inspect source
  code or signatures, never mock, patch or fake the project's own objects (no Mock/MagicMock/fake environments).
- If the scenario is a build, a command or a directive (e.g. a documentation build, a management command, a CLI
  call), run it for real the way the user does: write a tiny project into a temporary directory (`tempfile`), run it
  through the project's public API or entry point, and return the relevant part of the output (never a path).
- RETURN the user-visible outcome the request talks about: the printed or returned value, the produced output, or
  the error (do not catch exceptions; a raised exception is recorded by the harness). Return plain data
  (str/int/float/bool/None/list/dict/tuple).
- Start each docstring with the obligation ID it exercises (`O03: ...`), or `PRESERVE: ...` for behaviour the
  request says already works and must keep working.
- Import project names inside each function (names from the New Interfaces section may not exist yet).
- Deterministic only: no randomness, time, network, sleeping, absolute temp paths, or object ids in returns.
  Use only the standard library and the project's own modules. No pytest.
{feedback}Reply with the module in one ```python block and nothing else."""


DIFF = GENERIC.replace("""# Relevant source (current, unchanged code)
{sources}
""", """# Relevant source (current, unchanged code)
{sources}

# Candidate patches (shuffled; nothing is known about which, if any, is correct; test files omitted)
@@DIFFS@@
""").replace("""Write a Python module with 12-20 functions""", """First, silently work out where these patches would
behave DIFFERENTLY for a user of the project: inputs or situations where one patch gives a different result,
state, output or error than another (or than the unchanged code). Then write probes aimed at those differences.

Write a Python module with 12-20 functions""").replace("""- Cover every obligation, preferring edge cases""", """- Most probes (at least 8) must target a difference you found between the patches; give its letters in the
  docstring after the obligation ID (`O03 [A vs C]: ...`). The others cover the remaining obligations.
- Use only names that exist in the unchanged code or are named in the change request. NEVER call a function, class
  or attribute that only some patch introduces, and never call private names (leading underscore): drive the
  difference through the public entry points the user would call. Never inspect source code or patch text.
- Cover every obligation, preferring edge cases""")
assert DIFF.count("@@DIFFS@@") == 1 and "at least 8" in DIFF and "silently" in DIFF

TEST_PATH = re.compile(r"(^|/)(tests?|testing)(/|$)|(^|/)test_[^/]*$|_tests?\.py$|(^|/)conftest\.py$")


def diffs_block(iid: str, run: Path, cap: int = int(os.environ.get("S4_CAP", "6000"))) -> str:
    """Candidate patches without test files, truncated, shuffled, lettered; labels never shown."""
    from driver import sample_candidates
    patches = [c["patch"] for c in sample_candidates(iid, run)]
    random.Random(f"{iid}-s4").shuffle(patches)
    out = []
    for i, p in enumerate(patches):
        files = re.split(r"(?m)^(?=diff --git )", p)
        keep = [f for f in files if f.strip() and not TEST_PATH.search((re.match(r"diff --git a/(\S+)", f) or [None, ""])[1])]
        body = "".join(keep).strip() or "(empty patch: no change outside tests)"
        if len(body) > cap:
            body = body[:cap] + "\n... (truncated)"
        out.append(f"## Patch {chr(65 + i)}\n```diff\n{body}\n```")
    return "\n\n".join(out).replace("{", "{{").replace("}", "}}")

PROMPTS = {"generic": GENERIC, "scenario": SCENARIO, "diff": DIFF}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tasks"); ap.add_argument("--run", action="append", required=True, help="variant=run_dir")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    runs = [(v, Path(d)) for v, d in (x.split("=", 1) for x in a.run)]
    tasks = json.loads(Path(a.tasks).read_text())

    def present(img):
        return subprocess.run(["docker", "image", "inspect", img], capture_output=True, timeout=120).returncode == 0
    for iid in tasks:
        if shutil.disk_usage(P.DATA_DISK).free / 1e9 < P.MIN_FREE_GB:
            print("[stop] disk", flush=True); break
        img = v1_task.load_task(iid)["docker_image"]
        had_image = present(img)
        for variant, run in runs:
            P.PROMPT = PROMPTS[variant]
            if variant == "diff":
                P.PROMPT = DIFF.replace("@@DIFFS@@", diffs_block(iid, run))
            print(f"[task] {iid} {variant}", flush=True)
            try:
                gen = P.process(iid, run, a.workers)
                print(f"       {gen['attempts']}", flush=True)
            except Exception as e:  # record and continue
                (run / "tasks" / iid / "probes").mkdir(parents=True, exist_ok=True)
                (run / "tasks" / iid / "probes" / "ERROR.txt").write_text(f"{type(e).__name__}: {e}")
                print(f"       ERROR {type(e).__name__}: {e}", flush=True)
        if not had_image:  # we pulled it; free the disk again
            subprocess.run(["docker", "rmi", img], capture_output=True)


if __name__ == "__main__":
    main()
