"""TestGRAD reimplemented on SWE-bench Pro (plan: formalspec-paper/experiments/m6_testgrad_pro/PLAN.md).

The optimizer reads the base repository (no .git), writes CRUD updates to its test files, and the suite runs on all 16
candidates until some node separates them (differential loss 0) or T_MAX steps pass. A checker then decides, per
differential node, whether passing or failing is correct. It never sees hidden tests, labels, or candidate diffs.
Usage: python3 m4/testgrad.py <m4 run dir> <task list json> <out dir> --cap-usd 28 [--tasks-limit N] [--parallel 3]
Output: <out dir>/<iid>/{steps.jsonl, result.json}; <out dir>/spend.json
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
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openai import OpenAI

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import run_pipeline as rp  # noqa: E402
import v1_task  # noqa: E402
from driver import DATA_DISK, sample_candidates  # noqa: E402
from eval import BALANCED  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402

MODEL = os.environ.get("LLM_MODEL", "qwen-plus")  # M8: glm-5.1
PRICE = tuple(float(x) * 1e-6 for x in os.environ.get("LLM_PRICE", "0.40,1.20").split(","))  # USD per token: input, output
T_MAX, BETA, MOMENTUM_SHOWN, CHECKED_NODES = 8, 2, 5, 15
FIRST_CALLS, LATER_CALLS, TOOL_CHARS, TRACE_CHARS = 12, 4, 4000, 1500
WORKERS = 4  # containers per forward pass

SYSTEM = """You are a test-suite optimizer for patch selection. Several candidate patches were written for the change
request below; you will not see them. Your goal is a test suite on which the candidates behave DIFFERENTLY: at least one
test must pass on some candidates and fail on others, and a test should pass exactly when the change request is met.

You evolve the repository's own pytest suite with CRUD operations:
- Read: inspect existing tests and code with the tools (list_dir, read_file, grep) to reuse the project's test
  infrastructure: (1) project API imports and module paths, (2) assertion utilities and their signatures, (3) setUp
  bodies and conftest.py fixtures, (4) test base classes, (5) expected literal values and contracts from similar tests,
  (6) shared helper or factory functions.
- Create: write a new test file (full content).
- Update: edit an existing test file in place (exact old -> new replacement), e.g. a stale assertion whose expected value
  changes with the requested behavior.
- Delete: deselect a test that is confirmed obsolete under the requested behavior (pytest node id).
Only files named test_*.py under a test/ or tests/ directory may be written or edited. Tests run inside the project's
environment with pytest, without network. Assert the NEW behavior the change request asks for, not the old behavior.
Keep each written test file under 200 lines. Finish every step with exactly one submit_update call."""

TOOLS = [
    {"type": "function", "function": {"name": "list_dir", "description": "List a directory of the repository.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "Read lines of a repository file.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "start": {"type": "integer"},
                                                      "lines": {"type": "integer"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "grep", "description": "Search Python files for a regex (grep -E).",
     "parameters": {"type": "object", "properties": {"pattern": {"type": "string"}, "path": {"type": "string"}},
                    "required": ["pattern"]}}},
    {"type": "function", "function": {"name": "submit_update", "description": "Submit this step's CRUD update.",
     "parameters": {"type": "object", "properties": {
         "analysis": {"type": "string", "description": "Why the current suite is non-differential and what changes."},
         "checklist": {"type": "string", "description": "The six-aspect test-infrastructure checklist (step 1)."},
         "write": {"type": "array", "items": {"type": "object", "properties": {
             "path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}},
         "edit": {"type": "array", "items": {"type": "object", "properties": {
             "path": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}},
             "required": ["path", "old", "new"]}},
         "delete": {"type": "array", "items": {"type": "string"}}}, "required": ["analysis"]}}},
]

CHECK = """You select among candidate patches for the change request below, using tests that the candidates disagree on.
For each test, decide which outcome is correct for a patch that fully implements the change request without breaking
existing behavior: PASS (passing is correct), FAIL (failing is correct, e.g. the test asserts wrong or old behavior), or
UNSURE. A test may itself be wrong; judge it against the change request.

# Change request
{task}

# Tests on which the candidates differ
{tests}
Reply with JSON only: {{"verdicts": {{"<test id>": "PASS" | "FAIL" | "UNSURE", ...}}}}"""


class Budget:
    def __init__(self, path: Path, cap: float):
        self.path, self.cap, self.lock = path, cap, threading.Lock()
        self.d = json.loads(path.read_text()) if path.exists() else {"prompt": 0, "completion": 0, "usd": 0.0}

    def add(self, usage) -> None:
        with self.lock:
            self.d["prompt"] += usage.prompt_tokens; self.d["completion"] += usage.completion_tokens
            self.d["usd"] = round(self.d["prompt"] * PRICE[0] + self.d["completion"] * PRICE[1], 4)
            self.path.write_text(json.dumps(self.d))

    def over(self) -> bool:
        return self.d["usd"] >= self.cap


class OverBudget(Exception):
    pass


def chat(client, budget, messages, tools=None, max_tokens=12000, force=None):
    if budget.over():
        raise OverBudget
    if force and tools:  # M8: GLM-5.1 on DashScope ignores a forced tool_choice, so offer only the forced tool
        tools = [t for t in tools if t["function"]["name"] == force]
    kw = {"tools": tools, "tool_choice": {"type": "function", "function": {"name": force}} if force else "auto"} if tools else {}
    for attempt in range(4):
        try:
            r = client.chat.completions.create(model=MODEL, messages=messages, temperature=0.2,
                                               max_tokens=max_tokens, timeout=300, **kw)
            break
        except Exception as e:  # transient API errors; the fourth failure propagates
            if attempt == 3:
                raise
            print(f"  [llm] retry after {type(e).__name__}: {e}", flush=True)
    budget.add(r.usage)
    return r.choices[0].message, r.usage


# ---------- Read tools over the base clone ----------

def safe(root: Path, p: str) -> Path | None:
    q = (root / (p or ".").lstrip("/")).resolve()
    return q if str(q).startswith(str(root.resolve())) else None


def tool(root: Path, name: str, args: dict) -> str:
    p = safe(root, args.get("path", "."))
    if p is None:
        return "error: path outside the repository"
    if name == "list_dir":
        if not p.is_dir():
            return "error: not a directory"
        out = "\n".join(sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir()))
    elif name == "read_file":
        if not p.is_file():
            return "error: no such file"
        lines = p.read_text(errors="replace").splitlines()
        s = max(1, int(args.get("start") or 1)); n = min(400, int(args.get("lines") or 200))
        out = "\n".join(f"{i}: {l}" for i, l in enumerate(lines[s - 1:s - 1 + n], s)) + f"\n[{len(lines)} lines total]"
    elif name == "grep":
        r = subprocess.run(["grep", "-rnE", "--include=*.py", args.get("pattern", ""), str(p)],
                           capture_output=True, text=True, timeout=60)
        out = "\n".join(l.replace(str(root) + "/", "") for l in r.stdout.splitlines()[:60]) or "(no match)"
    else:
        return "error: unknown tool"
    return out[:TOOL_CHARS] + (" ... [truncated]" if len(out) > TOOL_CHARS else "")


def testfile(path: str) -> bool:
    parts = Path(path).parts
    return path.endswith(".py") and Path(path).name.startswith("test_") and bool({"test", "tests"} & set(parts[:-1]))


# ---------- Suite state ----------

def apply_update(root: Path, suite: dict, deleted: set, upd: dict) -> list[str]:
    """Apply a CRUD update to suite (path -> content) and deleted (node ids). Returns problems for the optimizer."""
    problems = []
    for w in upd.get("write") or []:
        p = (w.get("path") or "").lstrip("/")
        if not testfile(p):
            problems.append(f"write {p}: not a test_*.py file under test/ or tests/"); continue
        suite[p] = w.get("content") or ""
    for e in upd.get("edit") or []:
        p = (e.get("path") or "").lstrip("/")
        if not testfile(p):
            problems.append(f"edit {p}: not a test_*.py file under test/ or tests/"); continue
        cur = suite.get(p)
        if cur is None:
            f = safe(root, p)
            cur = f.read_text(errors="replace") if f and f.is_file() else None
        if cur is None or (e.get("old") or "") not in cur or not e.get("old"):
            problems.append(f"edit {p}: old text not found"); continue
        suite[p] = cur.replace(e["old"], e.get("new") or "", 1)
    for n in upd.get("delete") or []:
        if n.split("::")[0] in suite or (safe(root, n.split("::")[0]) or Path("/nonexistent")).is_file():
            deleted.add(n)
    return problems


def added_lines(upd: dict) -> list[str]:
    text = "\n".join([w.get("content") or "" for w in upd.get("write") or []] +
                     [e.get("new") or "" for e in upd.get("edit") or []])
    out = []
    for l in text.splitlines():
        l = " ".join(l.split())
        if l and not l.startswith("#"):
            out.append(l)
    return out


def momentum(memory: list[list[str]]) -> list[list[str]]:
    """Maximal contiguous line sequences (length >= 2) present in at least BETA failed updates."""
    if len(memory) < BETA:
        return []
    support: dict[tuple, int] = {}
    for doc in memory:
        seen = set()
        for n in range(2, 13):
            for i in range(len(doc) - n + 1):
                seen.add(tuple(doc[i:i + n]))
        for s in seen:
            support[s] = support.get(s, 0) + 1
    freq = [s for s, k in support.items() if k >= BETA]
    fs = set(freq)
    maximal = [s for s in freq if not any(len(o) > len(s) and any(o[i:i + len(s)] == s for i in range(len(o) - len(s) + 1))
                                          for o in fs if len(o) == len(s) + 1)]
    maximal.sort(key=lambda s: (-len(s), s))
    return [list(s) for s in maximal[:MOMENTUM_SHOWN]]


# ---------- Forward pass ----------

def node_id(classname: str, name: str, files: list[str]) -> str:
    for p in sorted(files, key=len, reverse=True):
        mod = p[:-3].replace("/", ".")
        if classname == mod or classname.startswith(mod + "."):
            rest = classname[len(mod) + 1:]
            return p + ("::" + rest.replace(".", "::") if rest else "") + "::" + name
    return f"{classname}::{name}"


def parse_junit(path: Path, files: list[str]) -> dict:
    out = {}
    try:
        cases = list(ET.parse(path).iter("testcase"))
    except (ET.ParseError, OSError):
        return out
    for tc in cases:
        nid = node_id(tc.get("classname") or "", tc.get("name") or "", files)
        bad = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
        if tc.find("skipped") is not None:
            out[nid] = ("SKIP", "")
        elif bad is not None:
            out[nid] = ("FAIL", ((bad.get("message") or "") + "\n" + (bad.text or ""))[-TRACE_CHARS:])
        else:
            out[nid] = ("PASS", "")
    return out


def run_chunk(inst: dict, patches: dict[str, str], suite: dict, deleted: set, timeout_s: int = 3600) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="m6tg_", dir=Path(DATA_DISK) / "anon" / ".m6tg_tmp"))
    try:
        names = list(patches)
        for i, n in enumerate(names):
            (tmp / f"p{i}.patch").write_text(strip_binary_hunks(patches[n])[0])
        for p, content in suite.items():
            f = tmp / "suite" / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(content)
        files = " ".join(sorted(suite))
        desel = " ".join(f"--deselect '{n}'" for n in sorted(deleted) if "'" not in n)
        exports = "".join(f"export {k}={json.dumps(str(v))}\n" for k, v in inst.get("test_env", {}).items())
        xvfb = ("Xvfb :99 -screen 0 1024x768x24 &>/dev/null & sleep 1; export DISPLAY=:99 QT_QPA_PLATFORM=offscreen\n"
                if "qutebrowser" in inst["instance_id"] else "")
        (tmp / "run.sh").write_text(f"""set +e
{exports}{xvfb}cd /app 2>/dev/null || cd /testbed || exit 97
for i in $(seq 0 {len(names) - 1}); do
  git reset -q --hard {inst['base_commit']} && git clean -fdq
  if [ -s /x/p$i.patch ]; then git apply /x/p$i.patch 2>/dev/null || git apply --3way /x/p$i.patch 2>/dev/null || patch --batch --fuzz=3 -p1 -i /x/p$i.patch >/dev/null 2>&1 || {{ echo APPLY_CANDIDATE_FAIL > /x/out_$i.txt; continue; }}; fi
  cp -r /x/suite/. ./
  timeout 900 python3 -m pytest -p no:cacheprovider -q -rA --tb=short --junitxml=/x/j_$i.xml {desel} {files} > /x/out_$i.txt 2>&1 < /dev/null
  echo "rc=$?" >> /x/out_$i.txt
done
chmod -R a+rw /x
""")
        try:
            subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
                            inst["docker_image"], "bash", "/x/run.sh"], capture_output=True, text=True, timeout=timeout_s)
        except subprocess.TimeoutExpired:
            pass
        res = {}
        for i, n in enumerate(names):
            f = tmp / f"out_{i}.txt"
            raw = f.read_text(errors="replace") if f.exists() else ""
            if raw.startswith("APPLY_CANDIDATE_FAIL"):
                res[n] = {"status": "APPLY_FAIL"}
            elif "rc=" not in raw or "rc=124" in raw:
                res[n] = {"status": "TIMEOUT"}
            else:
                nodes = parse_junit(tmp / f"j_{i}.xml", sorted(suite))
                res[n] = {"status": "OK", "nodes": nodes, "tail": "" if nodes else raw[-TRACE_CHARS:]}
        return res
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def forward(inst, patches, suite, deleted) -> dict:
    names = list(patches)
    chunks = [names[i::WORKERS] for i in range(WORKERS)]
    out = {}
    with ThreadPoolExecutor(WORKERS) as ex:
        for r in ex.map(lambda ch: run_chunk(inst, {n: patches[n] for n in ch}, suite, deleted), chunks):
            out.update(r)
    return out


def differential(results: dict) -> list[str]:
    ok = [r["nodes"] for r in results.values() if r["status"] == "OK"]
    all_nodes = sorted({n for nodes in ok for n in nodes})
    diff = []
    for n in all_nodes:
        st_ = {nodes.get(n, ("MISSING", ""))[0] == "PASS" for nodes in ok}
        if len(st_) == 2:
            diff.append(n)
    return diff


def feedback(results: dict, problems: list[str]) -> str:
    ok = {c: r for c, r in results.items() if r["status"] == "OK"}
    lines = [f"Candidates run: {len(ok)} of {len(results)} (others timed out or did not apply)."]
    lines += [f"Problem in your update: {p}" for p in problems]
    nodes = sorted({n for r in ok.values() for n in r["nodes"]})
    if not nodes:
        tails = [r.get("tail", "") for r in ok.values() if r.get("tail")]
        lines.append("No test was collected. Output tail from one candidate:\n" + (tails[0] if tails else "(none)"))
    for n in nodes[:30]:
        outs = [r["nodes"].get(n, ("MISSING", "")) for r in ok.values()]
        kinds = {o[0] for o in outs}
        msg = next((o[1] for o in outs if o[1]), "")
        lines.append(f"- {n}: {'/'.join(sorted(kinds))} on every candidate" + (f"\n  failure: {msg[-TRACE_CHARS:]}" if msg else ""))
    return "\n".join(lines)


# ---------- Optimizer step ----------

def loads(arguments: str | None):
    """Tool arguments as a dict, tolerating raw control characters and invalid backslash escapes in code strings."""
    s = arguments or ""
    for tail in ("", "}", "]}", "\"}]}", "\"}"):  # the model sometimes stops one closing bracket short
        v = _loads(s + tail)
        if v is not None:
            return v
    return None


def _loads(s: str):
    for f in (json.loads, lambda x: json.loads(x, strict=False),
              lambda x: json.loads(re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", x), strict=False)):
        try:
            v = f(s)
            return v if isinstance(v, dict) else None
        except json.JSONDecodeError:
            pass
    return None


def valid(arguments: str | None) -> str:
    v = loads(arguments)
    return "{}" if v is None else json.dumps(v)


def optimizer_step(client, budget, root, task, step, checklist, suite, deleted, fb, mom) -> tuple[dict, dict]:
    calls_left = FIRST_CALLS if step == 1 else LATER_CALLS
    if step == 1:
        user = (f"# Change request\n{task}\n\nStep 1. Read the repository's relevant tests and code first, then submit the "
                f"first CRUD update. Include the six-aspect checklist in submit_update.checklist. "
                f"You have {calls_left} tool calls before you must submit.")
    else:
        shown = "\n\n".join(f"### {p}\n```python\n{c[-6000:]}\n```" for p, c in sorted(suite.items())) or "(nothing yet)"
        mom_txt = "\n\n".join("\n".join(s) for s in mom) or "(none yet)"
        user = (f"# Change request\n{task}\n\n# Your test-infrastructure checklist\n{checklist}\n\n"
                f"# Current suite (files you wrote or edited; tails shown)\n{shown}\n\nDeselected: {sorted(deleted) or 'none'}\n\n"
                f"# Execution result: loss 1, the suite does NOT separate the candidates\n{fb}\n\n"
                f"# Momentum: line sequences that recurred in earlier failed updates (avoid these directions)\n{mom_txt}\n\n"
                f"Step {step}. 1) Explain why the suite is still non-differential. 2) Identify the failed direction in "
                f"the momentum. 3) Submit one CRUD update. You have {calls_left} tool calls before you must submit.")
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
    tokens = {"prompt": 0, "completion": 0, "tool_calls": 0}
    for _ in range(calls_left + 6):
        m, u = chat(client, budget, msgs, TOOLS if calls_left > 0 else [TOOLS[-1]],
                    force=None if calls_left > 0 else "submit_update")
        tokens["prompt"] += u.prompt_tokens; tokens["completion"] += u.completion_tokens
        if not m.tool_calls:
            msgs += [{"role": "assistant", "content": m.content or ""},
                     {"role": "user", "content": "Call submit_update now."}]
            continue
        msgs.append({"role": "assistant", "content": m.content or "", "tool_calls": [
            {"id": tc.id, "type": "function", "function": {"name": tc.function.name, "arguments": valid(tc.function.arguments)}}
            for tc in m.tool_calls]})  # the API rejects a history with invalid JSON arguments
        for tc in m.tool_calls:
            args = loads(tc.function.arguments or "{}")
            if tc.function.name == "submit_update" and args is not None:
                return args, tokens
            if args is None:
                tokens["invalid_args"] = tokens.get("invalid_args", 0) + 1
                tokens["invalid_tail"] = (tc.function.arguments or "")[-300:]
            calls_left -= 1; tokens["tool_calls"] += 1
            out = "error: arguments were not valid JSON; resend the call with valid JSON" if args is None else \
                tool(root, tc.function.name, args) if calls_left >= 0 else "error: no tool calls left; call submit_update"
            msgs.append({"role": "tool", "tool_call_id": tc.id, "content": out})
    return {"analysis": "(no update submitted)"}, tokens


# ---------- Checker ----------

def test_source(root: Path, suite: dict, nid: str) -> str:
    path, *names = nid.split("::")
    f = safe(root, path)
    src = suite.get(path) or (f.read_text(errors="replace") if f and f.is_file() else "")
    try:
        body, seg = ast.parse(src).body, None
        for n in [x.split("[")[0] for x in names]:
            hit = [d for d in body if getattr(d, "name", None) == n]
            if not hit:
                break
            seg, body = hit[0], getattr(hit[0], "body", [])
        text = ast.get_source_segment(src, seg) if seg is not None else ""
    except (SyntaxError, ValueError):
        text = ""
    lines = (text or "(source not found)").splitlines()
    return "\n".join(lines[:60]) + ("\n... [truncated]" if len(lines) > 60 else "")


def check(client, budget, root, task, suite, results, diff) -> tuple[dict, dict]:
    ok = {c: r for c, r in results.items() if r["status"] == "OK"}

    def split(n):
        p = sum(r["nodes"].get(n, ("MISSING",))[0] == "PASS" for r in ok.values())
        return p, len(ok) - p
    chosen = sorted(diff, key=lambda n: (abs(split(n)[0] - split(n)[1]), n))[:CHECKED_NODES]
    blocks = []
    for n in chosen:
        p, f = split(n)
        msg = next((r["nodes"][n][1] for r in ok.values() if n in r["nodes"] and r["nodes"][n][1]), "")
        if not msg:
            msg = "(missing on some candidates: not collected)"
        blocks.append(f"## {n}\nPasses on {p} candidates, fails on {f}.\n```python\n{test_source(root, suite, n)}\n```\n"
                      f"Failure message on a failing candidate:\n{msg[-800:]}\n")
    m, u = chat(client, budget, [{"role": "user", "content": CHECK.format(task=task, tests="\n".join(blocks))}],
                max_tokens=2000)
    txt = m.content or ""
    mm = re.search(r"\{.*\}", txt, re.S)
    try:
        v = json.loads(mm.group(0)).get("verdicts", {}) if mm else {}
    except json.JSONDecodeError:
        v = {n: x for n, x in re.findall(r'"([^"]+)"\s*:\s*"(PASS|FAIL|UNSURE)"', txt)}
    verdicts = {n: str(v.get(n, "UNSURE")).upper() for n in chosen}
    return verdicts, {"prompt": u.prompt_tokens, "completion": u.completion_tokens, "raw": txt[-3000:]}


def scores(results: dict, verdicts: dict) -> dict:
    out = {}
    for c, r in results.items():
        if r["status"] != "OK":
            out[c] = None; continue
        s = 0
        for n, v in verdicts.items():
            passed = r["nodes"].get(n, ("MISSING",))[0] == "PASS"
            s += (v == "PASS" and passed) or (v == "FAIL" and not passed)
        out[c] = s
    return out


# ---------- Task loop ----------

def process(t: str, run: Path, out: Path, client, budget) -> dict:
    d = out / t; d.mkdir(parents=True, exist_ok=True)
    if (d / "result.json").exists():
        return json.loads((d / "result.json").read_text())
    t0 = time.time()  # M8: wall-clock per task, for the cost comparison
    inst = v1_task.load_task(t)
    task = v1_task.instruction_text(inst)
    patches = {c["cid"]: c["patch"] for c in sample_candidates(t, run) if c["cid"] in BALANCED}
    root = rp._clone_at(inst["repo"], inst["base_commit"])
    shutil.rmtree(root / ".git", ignore_errors=True)  # no history: the fix commit must stay invisible
    try:
        (d / "steps.jsonl").unlink(missing_ok=True)
        suite, deleted, memory, checklist, fb, mom = {}, set(), [], "", "", []
        results, diff, step = {}, [], 0
        for step in range(1, T_MAX + 1):
            t1 = time.time()
            upd, tok = optimizer_step(client, budget, root, task, step, checklist, suite, deleted, fb, mom)
            tok["llm_seconds"] = round(time.time() - t1, 1)
            if step == 1:
                checklist = (upd.get("checklist") or "")[:4000]
            problems = apply_update(root, suite, deleted, upd)
            results = forward(inst, patches, suite, deleted) if suite else \
                {c: {"status": "OK", "nodes": {}, "tail": "no test file was written"} for c in patches}
            diff = differential(results)
            with (d / "steps.jsonl").open("a") as fh:
                fh.write(json.dumps({"step": step, "update": upd, "problems": problems, "tokens": tok,
                                     "loss": int(not diff), "n_diff": len(diff),
                                     "status": {c: r["status"] for c, r in results.items()},
                                     "nodes": {c: {n: s[0] for n, s in r.get("nodes", {}).items()} for c, r in results.items()}}) + "\n")
            print(f"  {t[:60]} step {step} loss {int(not diff)} diff {len(diff)} suite {len(suite)} files", flush=True)
            if diff:
                break
            memory.append(added_lines(upd))
            mom = momentum(memory)
            fb = feedback(results, problems)
        verdicts, ctok = check(client, budget, root, task, suite, results, diff) if diff else ({}, {})
        res = {"instance_id": t, "steps": step, "loss": int(not diff), "n_diff": len(diff), "verdicts": verdicts,
               "checker": ctok, "scores": scores(results, verdicts) if diff else {c: 0 for c in patches},
               "suite": suite, "deleted": sorted(deleted), "wall_seconds": round(time.time() - t0, 1),
               "test_runs": step * len(patches)}
        (d / "result.json").write_text(json.dumps(res))
        return res
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--cap-usd", type=float, default=28.0); ap.add_argument("--tasks-limit", type=int, default=0)
    ap.add_argument("--parallel", type=int, default=3)
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (Path(DATA_DISK) / "anon" / ".m6tg_tmp").mkdir(exist_ok=True)
    tasks = json.loads(Path(a.tasks).read_text())
    tasks = tasks[:a.tasks_limit] if a.tasks_limit else tasks
    budget = Budget(out / "spend.json", a.cap_usd)
    client = OpenAI(api_key=os.environ["QWEN_API_KEY"], base_url=rp._QWEN_BASE_URL)

    def present(img):
        return subprocess.run(["docker", "image", "inspect", img], capture_output=True, timeout=120).returncode == 0

    def one(t):
        img = v1_task.load_task(t)["docker_image"]
        had = present(img)
        try:
            r = process(t, run, out, client, budget)
            print(f"[done] {t[:60]} steps {r['steps']} loss {r['loss']} diff {r['n_diff']} ${budget.d['usd']:.2f}", flush=True)
        except OverBudget:
            print(f"[stop] budget reached before {t}", flush=True)
        except Exception as e:  # record and continue; never hide
            (out / t).mkdir(parents=True, exist_ok=True)
            (out / t / "ERROR.txt").write_text(f"{type(e).__name__}: {e}")
            print(f"[error] {t[:60]} {type(e).__name__}: {e}", flush=True)
        finally:
            if not had:
                subprocess.run(["docker", "rmi", img], capture_output=True)
    with ThreadPoolExecutor(a.parallel) as ex:
        list(ex.map(one, tasks))
    print(f"spend ${budget.d['usd']:.2f}", flush=True)


if __name__ == "__main__":
    main()
