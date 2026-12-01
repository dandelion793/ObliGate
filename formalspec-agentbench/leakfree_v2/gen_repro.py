"""Obligation-driven reproduction-test generation (leak-free replacement for FAIL_TO_PASS).

From the PR description, requirements, and interface (nothing hidden), an LLM writes a
new pytest file whose tests each encode one requirement. A test is kept only if it fails
on the base commit inside the sanitized V2 container. The kept tests then play the role
the hidden FAIL_TO_PASS tests used to play: trace localization, candidate selection, and
the debug loop.
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
import ast
from pathlib import Path

import run_pipeline as rp

_IDENT = re.compile(r"`([A-Za-z_][A-Za-z0-9_./]*)`|\b([a-z]+_[a-z0-9_]+|[A-Z][a-z]+[A-Z][A-Za-z]+)\b")


def _obligations(requirements: str) -> list[dict]:
    """Give every non-empty requirement bullet a stable, auditable identifier.

    The IDs are part of the experimental artifact, rather than an assertion that an
    LLM actually produced one test for every bullet.
    """
    lines = [re.sub(r"^\s*(?:[-*+] |\d+[.)] )", "", line).strip()
             for line in requirements.splitlines()]
    items = [line for line in lines if line]
    if not items:
        items = [requirements.strip()] if requirements.strip() else []
    return [{"id": f"O{i:02d}", "text": item} for i, item in enumerate(items, 1)]


def _test_obligation_map(content: str, test_path: str, obligations: list[dict]) -> dict[str, str | None]:
    """Map collected test node IDs to an explicitly tagged obligation when possible."""
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return {}
    known = {o["id"] for o in obligations}
    fallback = iter([o["id"] for o in obligations])
    mapping: dict[str, str | None] = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or not node.name.startswith("test"):
            continue
        doc = ast.get_docstring(node) or ""
        matched = re.search(r"\b(O\d{2})\b", doc)
        oid = matched.group(1) if matched and matched.group(1) in known else next(fallback, None)
        mapping[f"{test_path}::{node.name}"] = oid
    return mapping


def _keywords(inst: dict) -> set[str]:
    text = "\n".join([inst["problem_statement"], inst["requirements"], inst["interface"]])
    kws = set()
    for a, b in _IDENT.findall(text):
        for tok in re.split(r"[./]", a or b):
            if len(tok) >= 4:
                kws.add(tok.lower())
    return kws


def _rank_files(repo_path: Path, kws: set[str]) -> tuple[list[str], list[str]]:
    files = subprocess.run(["git", "ls-files", "*.py"], cwd=repo_path,
                           capture_output=True, text=True).stdout.split()
    def score(f: str) -> int:
        name = f.lower()
        s = sum(3 for k in kws if k in Path(name).stem) + sum(1 for k in kws if k in name)
        return s
    def is_test(f: str) -> bool:
        return bool(re.search(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$", f))
    ranked = sorted((f for f in files if score(f) > 0), key=lambda f: -score(f))
    src = [f for f in ranked if not is_test(f)][:40]
    tst = [f for f in ranked if is_test(f)][:25]
    if not tst:
        tst = [f for f in files if is_test(f)][:25]
    return src, tst


def _symbol_locations(repo_path: Path, inst: dict) -> list[str]:
    """Where are the identifiers named in the request defined at the base commit?"""
    text = "\n".join([inst["problem_statement"], inst["requirements"], inst["interface"]])
    names = {n.split(".")[-1] for n in re.findall(r"`([A-Za-z_][A-Za-z0-9_.]*)`", text)}
    names = {n for n in names if len(n) >= 3 and not n.isupper()}
    locs = []
    for n in sorted(names)[:30]:
        r = subprocess.run(["git", "grep", "-nE", rf"^\s*(def|class|async def)\s+{re.escape(n)}\b", "--", "*.py"],
                           cwd=repo_path, capture_output=True, text=True)
        hits = [h for h in r.stdout.splitlines() if not re.search(r"(^|/)tests?/", h)][:3]
        locs += [f"{n}: " + h.split(":", 2)[0] + ":" + h.split(":", 2)[1] for h in hits]
    return locs


def _json_block(text: str) -> dict:
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S) or re.search(r"(\{.*\})", text, re.S)
    return json.loads(m.group(1))


def _pick_context(inst: dict, src: list[str], tst: list[str], locs: list[str]) -> dict:
    prompt = f"""You are preparing to write reproduction tests for a change request.

# Change request
{inst['problem_statement']}

## Requirements
{inst['requirements']}

## New interfaces
{inst['interface']}

# Where named identifiers are defined at the current commit (authoritative)
{chr(10).join(locs) or '(none found)'}

# Candidate source files
{chr(10).join(src)}

# Candidate existing test files
{chr(10).join(tst)}

Pick at most 4 source files that the tests must import or exercise, and the ONE existing test
file whose directory and import style the new tests should follow. Reply with JSON only:
{{"source_files": ["..."], "style_test_file": "..."}}"""
    return _json_block(rp._call_llm([{"role": "user", "content": prompt}], temperature=0.0, max_tokens=512))


def _write_tests(inst: dict, repo_path: Path, ctx: dict, test_path: str, locs: list[str], feedback: str = "") -> str:
    def read(p: str, n: int) -> str:
        f = repo_path / p
        return "\n".join(f.read_text(errors="replace").splitlines()[:n]) if f.is_file() else "(missing)"
    sources = "\n\n".join(f"### {p}\n```python\n{read(p, 400)}\n```" for p in ctx.get("source_files", [])[:4])
    style = ctx.get("style_test_file", "")
    obligations = _obligations(inst["requirements"])
    obligation_text = chr(10).join(f"- {o['id']}: {o['text']}" for o in obligations) or "(none supplied)"
    prompt = f"""Write a NEW pytest file `{test_path}` with reproduction tests for this change request.

# Change request
{inst['problem_statement']}

## Requirements
{inst['requirements']}

## Obligation ledger
{obligation_text}

## New interfaces
{inst['interface']}

# Where named identifiers are defined (import them from exactly these modules)
{chr(10).join(locs) or '(none found)'}

# Relevant source (current, unfixed code)
{sources}

# Style reference: {style}
```python
{read(style, 80)}
```

Rules:
- Aim to cover each obligation with one or more tests (2-8 tests total). Start every test docstring with its
  obligation ID, such as `O01: ...`. Multiple tests may cover one obligation; do not invent IDs.
- Each test must FAIL on the current code and PASS once the change request is implemented correctly.
- Assert on observable behavior named in the requirements (return values, raised errors, outputs). Don't assert on private details the requirements don't mention.
- Use only the standard library, pytest, and the project's own modules. No network, no sleeping.
- Import existing names from the module where they are defined (see above). Import names that the New interfaces section introduces inside the test functions, so one missing name doesn't break collection of the others.
- Never wrap imports or calls in try/except, and never call pytest.fail. Let errors propagate.
- Never assert the CURRENT (buggy) behavior, e.g. pytest.raises for the bug itself. Assert only the behavior the requirements demand.
{('# Feedback from the previous attempt' + chr(10) + feedback) if feedback else ''}
Reply with the complete file in one ```python block and nothing else."""
    out = rp._call_llm([{"role": "user", "content": prompt}], temperature=0.2, max_tokens=4096)
    m = re.search(r"```python\s*(.*?)```", out, re.S)
    return (m.group(1) if m else out).strip() + "\n"


def _new_file_diff(path: str, content: str) -> str:
    lines = content.splitlines()
    body = "".join(f"+{ln}\n" for ln in lines)
    return (f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n"
            f"@@ -0,0 +1,{len(lines)} @@\n{body}")


def _run_in_container(inst: dict, test_path: str, content: str, xvfb: bool) -> tuple[dict, str]:
    """Run the new test file on the base commit; return ({node_id: outcome}, raw output)."""
    tmp = Path(tempfile.mkdtemp(prefix="repro_"))
    (tmp / "test_file.py").write_text(content)
    import shlex
    exports = "".join(f"export {k}={shlex.quote(str(v))}\n" for k, v in inst.get("test_env", {}).items())
    script = f"""{exports}cd /app 2>/dev/null || cd /testbed
git reset -q --hard {inst['base_commit']} && git clean -fdq
mkdir -p "$(dirname {test_path})" && cp /repro/test_file.py {test_path}
python3 -m pytest -p no:cacheprovider -rA -q --tb=short --junitxml=/repro/junit.xml {test_path} 2>&1 | tail -n 200
chmod a+rw /repro/junit.xml 2>/dev/null
"""
    (tmp / "run.sh").write_text(script)
    prefix = "Xvfb :99 -screen 0 1024x768x24 &>/dev/null & sleep 1 && DISPLAY=:99 " if xvfb else ""
    try:
        r = subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "",
                            "-v", f"{tmp}:/repro", inst["docker_image"],
                            "/bin/bash", "-c", f"{prefix}bash /repro/run.sh"],
                           capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired:  # shared host under load: no outcomes, so the attempt counts as broken
        return {}, "container timed out after 1800s"
    out = r.stdout + r.stderr
    outcomes = {}
    junit = tmp / "junit.xml"
    if junit.exists():
        import xml.etree.ElementTree as ET
        for tc in ET.parse(junit).iter("testcase"):
            node = _node_id(test_path, tc.get("classname") or "", tc.get("name"))
            bad = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
            if tc.find("skipped") is not None:
                continue
            if bad is not None and "collection failure" in (bad.get("message") or ""):
                outcomes["__collection_error__"] = ("ERROR", (bad.text or "")[-400:])
                continue
            outcomes[node] = ("FAILED", (bad.get("message") or "") + " " + (bad.text or "")[-400:]) \
                if bad is not None else ("PASSED", "")
    return outcomes, out


def _node_id(test_path: str, classname: str, name: str) -> str:
    module = test_path[:-3].replace("/", ".")
    cls = classname[len(module) + 1:] if classname.startswith(module + ".") else ""
    return f"{test_path}::{cls}::{name}" if cls else f"{test_path}::{name}"


_WRONG_REASON = re.compile(r"ImportError|ModuleNotFoundError|cannot import name|not found in|has no attribute|NameError")


def _classify(outcomes: dict, inst: dict) -> tuple[list[str], list[str], list[str]]:
    """Split base-commit outcomes into (valid failing, passing, failing for the wrong reason).
    Import/attribute errors count as valid only for names the New interfaces section introduces."""
    new_names = set(re.findall(r"`([A-Za-z_][A-Za-z0-9_]*)`", inst["interface"])) | \
                set(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]{2,})\b", inst["interface"])) \
                if not re.search(r"no new interfaces", inst["interface"], re.I) else set()
    valid, passing, wrong = [], [], []
    for node, (status, msg) in outcomes.items():
        if node == "__collection_error__":
            continue
        if status == "PASSED":
            passing.append(node)
        elif _WRONG_REASON.search(msg) and not any(n in msg for n in new_names):
            wrong.append(node)
        else:
            valid.append(node)
    return sorted(valid), sorted(passing), sorted(wrong)


def _module_name(path: str) -> str:
    mod = path[:-3].replace("/", ".")
    return mod[4:] if mod.startswith("lib.") else mod


def regression_tests(inst: dict, repo_path: Path, src_files: list[str], changed: set[str], cap: int = 30,
                     unfiltered: list | None = None) -> list[str]:
    """Existing tests (public code at base) for the affected modules that pass on base."""
    files = []
    for src in src_files:
        mod, stem = _module_name(src), Path(src).stem
        r = subprocess.run(["git", "grep", "-lE", rf"{re.escape(mod)}\b|import {re.escape(stem)}\b", "--", "*test*.py"],
                           cwd=repo_path, capture_output=True, text=True)
        hits = [f for f in r.stdout.split() if Path(f).name.startswith("test_")]
        named = [f for f in subprocess.run(["git", "ls-files", f"*test_{stem}.py"], cwd=repo_path,
                                           capture_output=True, text=True).stdout.split()]
        for f in named + hits:
            if f not in files:
                files.append(f)
    passed = []
    for f in files[:3]:
        outcomes, _ = _run_in_container(inst, f, (repo_path / f).read_text(errors="replace"),
                                        "qutebrowser" in inst["instance_id"])
        ok = [n for n, (s, _m) in outcomes.items() if s == "PASSED"]
        if unfiltered is not None:  # pre-pinning-filter set, for the "no pinning filter" ablation
            unfiltered += ok
        passed += [n for n in ok if not _pins_changed_behavior(repo_path / f, n, changed)]
    if unfiltered is not None:
        unfiltered[:] = sorted(unfiltered)[:cap]
    return sorted(passed)[:cap]


def _pins_changed_behavior(test_file: Path, node: str, named: set[str]) -> bool:
    """An existing test that directly calls a repo symbol the requirements change encodes the
    OLD contract (the real fix rewrites it), so it can't be a must-keep-passing regression test.
    `named` = symbols named in the request that are defined in the repo (from symbol grounding)."""
    import ast
    try:
        tree = ast.parse(test_file.read_text(errors="replace"))
    except SyntaxError:
        return False
    parts = node.split("::")[1:]
    scope = tree
    src = test_file.read_text(errors="replace")
    for name in parts:
        name = name.split("[")[0]
        nxt = next((n for n in ast.walk(scope) if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                    and n.name == name), None)
        if nxt is None:
            return False
        scope = nxt
    for call in ast.walk(scope):
        if isinstance(call, ast.Call):
            f = call.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if name in named:
                return True
    return False


def generate(inst: dict, out_dir: Path, max_attempts: int = 2, test_name: str = "test_leakfree_repro.py",
             grounding: bool = True, compute_regression: bool = True) -> dict:
    """Generate and validate reproduction tests. Writes repro.patch and repro.json to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    repo_path = rp._clone_at(inst["repo"], inst["base_commit"])
    src, tst = _rank_files(repo_path, _keywords(inst))
    locs = _symbol_locations(repo_path, inst) if grounding else []  # ablation: no symbol grounding
    ctx = _pick_context(inst, src, tst, locs)
    style = ctx.get("style_test_file") or (tst[0] if tst else "test/test_repro.py")
    test_path = str(Path(style).parent / test_name)
    xvfb = "qutebrowser" in inst["instance_id"]

    feedback, record = "", {}
    obligations = _obligations(inst["requirements"])
    for attempt in range(1, max_attempts + 1):
        content = _write_tests(inst, repo_path, ctx, test_path, locs, feedback)
        outcomes, raw = _run_in_container(inst, test_path, content, xvfb)
        failing, passing, wrong = _classify(outcomes, inst)
        broken = (not outcomes or "__collection_error__" in outcomes or re.search(r"collected 0 items", raw)
                  or re.search(r"SyntaxError|IndentationError|fixture '.*' not found", raw))
        record = {"attempt": attempt, "test_path": test_path, "context": ctx, "symbol_locations": locs,
                  "obligations": obligations,
                  "test_obligations": _test_obligation_map(content, test_path, obligations),
                  "fail_on_base": failing, "pass_on_base": passing, "wrong_reason": wrong,
                  "n_tests": len(outcomes),
                  "collection_problem": bool(broken)}
        if failing and not broken:
            break
        feedback = (f"The file did not work: {len(failing)} tests failed correctly, {len(passing)} passed on the "
                    f"unfixed code (they must fail), and {len(wrong)} failed because of imports or missing names "
                    f"(import from the defining modules listed above).\nTest output tail:\n{raw[-2500:]}")
    (out_dir / "repro_test.py").write_text(content)
    (out_dir / "repro_output.txt").write_text(raw)
    patch = _new_file_diff(test_path, content)
    (out_dir / "repro.patch").write_text(patch)
    record["patch_path"] = str(out_dir / "repro.patch")
    src_files = sorted({l.split(": ", 1)[1].rsplit(":", 1)[0] for l in locs} | set(ctx.get("source_files", [])[:2]))
    record["regression_source_files"] = src_files
    changed = {l.split(": ", 1)[0] for l in locs}
    record["regression_changed_symbols"] = sorted(changed)
    if compute_regression:
        unfiltered: list = []
        record["regression_tests"] = regression_tests(inst, repo_path, src_files, changed, unfiltered=unfiltered)
        record["regression_tests_unfiltered"] = unfiltered
    else:
        record["regression_tests"], record["regression_tests_unfiltered"] = [], []
    (out_dir / "repro.json").write_text(json.dumps(record, indent=2))
    subprocess.run(["rm", "-rf", str(repo_path)])
    return record
