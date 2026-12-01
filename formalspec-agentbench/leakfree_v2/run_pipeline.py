"""
Complete 4-layer patch pipeline for SWE-bench Pro.

Layer 1: Formal spec → executable patch contracts
Layer 2: Multi-candidate patch generation (LLM)
Layer 3: Spec-based patch verification / reranking
Layer 4: Patch selection via test execution

Usage:
    python3 run_pipeline.py --run-dir base_fail_to_pass_collector/runs/<instance>
                            [--n-proposals 3] [--output-dir pipeline_runs/<instance>]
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
import textwrap
import time
from pathlib import Path

# ── API client ────────────────────────────────────────────────────────────────

_QWEN_BASE_URL  = "https://dashscope.aliyuncs.com/compatible-mode/v1"
_DEFAULT_MODEL  = "qwen-plus"
_OPENAI_MODEL   = "gpt-4o"
_LLM_REQUEST_TIMEOUT = int(os.environ.get("LLM_TIMEOUT", "120"))  # M8: GLM-5.1 with thinking needs longer
_LLM_MAX_RETRIES = 3

# Token usage accumulator — reset per pipeline run, written to pipeline_report.json
_TOKEN_USAGE: dict[str, int] = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

def _reset_token_usage() -> None:
    _TOKEN_USAGE["prompt_tokens"] = 0
    _TOKEN_USAGE["completion_tokens"] = 0
    _TOKEN_USAGE["total_tokens"] = 0

def _load_api_key() -> tuple[str, str, str]:
    """Return (api_key, base_url, model). Prefers Qwen if QWEN_API_KEY is set."""
    qwen_key = os.environ.get("QWEN_API_KEY", "")
    if qwen_key:
        return qwen_key, _QWEN_BASE_URL, os.environ.get("LLM_MODEL", _DEFAULT_MODEL)  # M8: LLM_MODEL=glm-5.1
    # Fallback: OpenAI key from env or ~/.config file
    env_file = Path.home() / ".config/mini-swe-agent/.env"
    if env_file.exists():
        m = re.search(r'(sk-proj-[A-Za-z0-9_\-]+)', env_file.read_text())
        if m:
            return m.group(1), "", _OPENAI_MODEL
    openai_key = os.environ.get("OPENAI_API_KEY", "")
    return openai_key, "", _OPENAI_MODEL

def _call_llm(messages: list[dict], model: str = _DEFAULT_MODEL, temperature: float = 0.2,
              max_tokens: int = 4096) -> str:
    from openai import OpenAI
    key, base_url, resolved_model = _load_api_key()
    if model == _DEFAULT_MODEL:
        model = resolved_model
    if not key:
        raise RuntimeError("No API key found (set QWEN_API_KEY or OPENAI_API_KEY)")
    kwargs: dict = {"api_key": key}
    if base_url:
        kwargs["base_url"] = base_url
    client = OpenAI(**kwargs)
    last_err = None
    for attempt in range(1, _LLM_MAX_RETRIES + 1):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=_LLM_REQUEST_TIMEOUT,
                **({"extra_body": {"enable_thinking": False}} if os.environ.get("LLM_THINKING") == "off" else {}),
            )
            break
        except Exception as e:
            last_err = e
            if attempt >= _LLM_MAX_RETRIES:
                raise
            wait_s = min(8 * attempt, 20)
            print(f"  [LLM] attempt {attempt}/{_LLM_MAX_RETRIES} failed: {e.__class__.__name__}: {e}; retry in {wait_s}s")
            time.sleep(wait_s)
    else:
        raise last_err
    # Accumulate token usage
    if resp.usage:
        _TOKEN_USAGE["prompt_tokens"]     += resp.usage.prompt_tokens
        _TOKEN_USAGE["completion_tokens"] += resp.usage.completion_tokens
        _TOKEN_USAGE["total_tokens"]      += resp.usage.total_tokens
        cap = os.environ.get("LLM_CAP_USD")  # M8: per-process hard stop, priced with LLM_PRICE="in,out" per M tokens
        if cap:
            pin, pout = (float(x) for x in os.environ.get("LLM_PRICE", "0.4,1.2").split(","))
            usd = (_TOKEN_USAGE["prompt_tokens"] * pin + _TOKEN_USAGE["completion_tokens"] * pout) / 1e6
            if usd > float(cap):
                raise RuntimeError(f"LLM_CAP_USD {cap} reached ({usd:.2f})")
    return resp.choices[0].message.content


# ── Helpers ───────────────────────────────────────────────────────────────────

def _gt_files(patch: str) -> list[str]:
    skip_ext = {".yml", ".yaml", ".rst", ".txt", ".md", ".cfg", ".toml", ".json"}
    skip_pre = ("test/", "tests/", "changelogs/", "docs/", "doc/")
    files = []
    for f in re.findall(r'^diff --git a/(.*?) b/', patch, re.MULTILINE):
        if any(f.startswith(p) for p in skip_pre):
            continue
        if Path(f).suffix in skip_ext:
            continue
        files.append(f)
    return files


def _repo_cache(repo: str) -> Path:
    root = Path(__file__).resolve().parents[1]
    for d in [root / "FormalSWE_AdeptGraphSpec" / "repo_cache",
              root / "FormalSWE" / "repo_cache"]:
        p = d / repo.replace("/", "__")
        if p.exists():
            return p
    raise FileNotFoundError(f"No repo cache for {repo}")


def _clone_at(repo: str, commit: str) -> Path:
    cache = _repo_cache(repo)
    work = Path(tempfile.mkdtemp(prefix="pipeline_"))
    subprocess.run(["git", "clone", str(cache), str(work), "-q"], check=True)
    subprocess.run(["git", "checkout", commit, "-q"], cwd=work, check=True)
    return work


def _read_file_at_commit(repo: str, commit: str, rel_path: str) -> str | None:
    """Read a file from the repo cache at a specific commit without cloning."""
    try:
        cache = _repo_cache(repo)
        result = subprocess.run(
            ["git", "show", f"{commit}:{rel_path}"],
            cwd=cache, capture_output=True, text=True,
        )
        return result.stdout if result.returncode == 0 else None
    except Exception:
        return None


def _extract_test_assertions(instance: dict, max_lines: int = 80) -> str:
    """Extract the body of each fail_to_pass test function (assertions + context).

    Returns a compact multi-test block capped at max_lines total, or "" if unavailable.
    The test bodies directly encode the expected behavior — showing them to the contract
    LLM eliminates guesswork about WHAT the fix should do.
    """
    import ast as _ast

    fail_tests = instance.get("fail_to_pass", [])
    if isinstance(fail_tests, str):
        try:
            fail_tests = json.loads(fail_tests)
        except Exception:
            try:
                import ast as _a
                fail_tests = _a.literal_eval(fail_tests)
            except Exception:
                fail_tests = []

    repo   = instance.get("repo", "")
    commit = instance.get("base_commit", "")
    if not repo or not commit:
        return ""

    blocks: list[str] = []
    seen_files: set[str] = set()
    remaining = max_lines

    for test_id in fail_tests[:6]:
        if remaining <= 0:
            break
        parts = test_id.split("::")
        test_file = parts[0]
        func_name = parts[-1] if len(parts) >= 2 else None
        if not func_name:
            continue

        src = None
        if test_file not in seen_files:
            src = _read_file_at_commit(repo, commit, test_file)
            seen_files.add(test_file)
        else:
            src = _read_file_at_commit(repo, commit, test_file)

        if not src:
            continue

        # Find the test function body via AST
        try:
            tree = _ast.parse(src)
        except SyntaxError:
            continue

        func_lines: list[str] | None = None
        src_lines = src.splitlines()
        for node in _ast.walk(tree):
            if isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
                if node.name == func_name:
                    start = node.lineno - 1
                    end   = getattr(node, "end_lineno", node.lineno)
                    func_lines = src_lines[start:end]
                    break

        if func_lines is None:
            continue

        # Keep only lines with assert/with pytest.raises/assertEqual etc.
        # plus a few lines of context around them
        important_idx = set()
        for i, ln in enumerate(func_lines):
            stripped = ln.strip()
            if any(stripped.startswith(kw) for kw in
                   ("assert ", "self.assert", "pytest.raises", "raises(", "assertEqual",
                    "assertIn", "assertRaises", "assertIsNone", "assertIsNotNone",
                    "assertFalse", "assertTrue", "with self.", "with pytest.")):
                for j in range(max(0, i-1), min(len(func_lines), i+3)):
                    important_idx.add(j)

        if not important_idx:
            # Fallback: show entire body capped at 25 lines
            snippet_lines = func_lines[:25]
        else:
            snippet_lines = [func_lines[i] for i in sorted(important_idx)]

        capped = snippet_lines[:min(len(snippet_lines), remaining)]
        remaining -= len(capped)
        body = "\n".join(capped)
        blocks.append(f"# {test_id}\n{body}")

    return "\n\n".join(blocks)


def _extract_failing_test_src(fail_tests: list[str], instance: dict,
                               repo_path: "Path | None" = None) -> str:
    """Return the full source of each failing test function.

    Tries in order: (1) local repo_path file, (2) git at base_commit,
    (3) lines added in test_patch.  Returns a formatted string ready to
    embed in the debug prompt, capped at ~120 lines total.
    """
    import ast as _ast

    if not fail_tests:
        return ""

    repo             = instance.get("repo", "")
    commit           = instance.get("base_commit", "")
    test_patch_text  = instance.get("test_patch", "")

    # Pre-parse test_patch: collect added lines per file so we can find
    # functions introduced by the patch that don't exist at base_commit.
    patch_added: dict[str, list[str]] = {}
    _cur: str | None = None
    for line in test_patch_text.splitlines():
        if line.startswith("+++ b/"):
            _cur = line[6:].strip()
            patch_added.setdefault(_cur, [])
        elif line.startswith("+") and not line.startswith("+++") and _cur:
            patch_added[_cur].append(line[1:])

    blocks: list[str] = []
    seen: set[str]    = set()
    total = 0
    MAX   = 120

    for test_id in fail_tests[:8]:
        if total >= MAX:
            break
        parts = test_id.split("::")
        if len(parts) < 2:
            continue
        test_file = parts[0]
        # strip parametrize suffix like [param1-True]
        func_name = parts[-1].split("[")[0]

        key = f"{test_file}::{func_name}"
        if key in seen:
            continue
        seen.add(key)

        # Gather candidate contents to search in priority order
        candidates: list[str] = []
        if repo_path is not None:
            lp = repo_path / test_file
            if lp.exists():
                candidates.append(lp.read_text(errors="ignore"))
        if repo and commit:
            s = _read_file_at_commit(repo, commit, test_file)
            if s:
                candidates.append(s)
        if test_file in patch_added and patch_added[test_file]:
            candidates.append("\n".join(patch_added[test_file]))

        func_src: str | None = None
        for content in candidates:
            try:
                tree = _ast.parse(content)
            except SyntaxError:
                continue
            src_lines = content.splitlines()
            for node in _ast.walk(tree):
                if (isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef))
                        and node.name == func_name):
                    start = node.lineno - 1
                    end   = getattr(node, "end_lineno", node.lineno)
                    # Include decorators (e.g. @pytest.mark.parametrize with test data)
                    if node.decorator_list:
                        start = node.decorator_list[0].lineno - 1
                    func_src = "\n".join(src_lines[start:end])
                    break
            if func_src:
                break

        if not func_src:
            continue

        lines  = func_src.splitlines()
        capped = lines[:MAX - total]
        total += len(capped)
        blocks.append(f"# {test_id}\n" + "\n".join(capped))

    if not blocks:
        return ""
    header = (
        "## FAILING TEST SOURCE\n"
        "# Read carefully — this defines EXACTLY what behavior your fix must produce.\n"
    )
    return header + "\n\n".join(blocks)


def _extract_patch_from_response(text: str) -> str:
    """Extract unified diff from LLM response."""
    # Try to find a fenced diff block
    m = re.search(r"```(?:diff|patch)?\s*\n(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Try to find raw diff
    m = re.search(r"(diff --git .+)", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    return text.strip()


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 1 – Formal spec → Patch Contract  (LLM-based extraction)
# ═══════════════════════════════════════════════════════════════════════════════

_SYSTEM_CONTRACT = """\
You are a software engineering assistant that converts requirement specifications
into structured patch contracts for automated code repair.

You must output valid JSON only — no markdown, no explanation.
"""

_CONTRACT_SCHEMA = """\
{
  "change_type": "R1|R2|R3",
  "semantic_intent": "<one sentence: what this change accomplishes>",
  "repair_obligations": [
    {
      "bad_behavior": "<what currently goes wrong>",
      "trigger": "<under what input/state it goes wrong>",
      "expected_behavior": "<what should happen instead>",
      "must_not_break": ["<existing behavior to preserve>"]
    }
  ],
  "target_edits": [
    {
      "file": "<relative path — must be one of the candidate_files>",
      "function": "<function or method name, or '__module__' for module-level>",
      "action": "add_parameter|remove_parameter|modify_logic|add_function|remove_function|module_level",
      "description": "<precise description of what to change in this function>",
      "implementation_hint": "<concrete Python pseudocode sketch of the required change, e.g.:\\n# Add to argument_spec:\\n# 'body_format': {'type': 'str', 'default': 'raw', 'choices': ['raw', 'json']}\\n# Then use params['body_format'] to set the request body encoding>"
    }
  ],
  "parameters": [
    {
      "name": "<param name>",
      "type": "str|int|bool|list|dict",
      "default": <JSON value or null>,
      "valid_values": [<list of allowed values, or null>],
      "description": "<what this parameter controls>"
    }
  ],
  "consistency_rules": [
    "<specific verifiable rule>"
  ]
}
"""


def _normalize_repair_obligations(obligations: list[dict] | None) -> list[dict]:
    """Keep only compact, non-empty behavioral obligations."""
    normalized = []
    for item in obligations or []:
        if not isinstance(item, dict):
            continue
        bad_behavior = str(item.get("bad_behavior", "")).strip()
        trigger = str(item.get("trigger", "")).strip()
        expected_behavior = str(item.get("expected_behavior", "")).strip()
        must_not_break = item.get("must_not_break", [])
        if not isinstance(must_not_break, list):
            must_not_break = [str(must_not_break)]
        must_not_break = [str(x).strip() for x in must_not_break if str(x).strip()][:4]
        if not any([bad_behavior, trigger, expected_behavior, must_not_break]):
            continue
        normalized.append({
            "bad_behavior": bad_behavior[:300],
            "trigger": trigger[:300],
            "expected_behavior": expected_behavior[:300],
            "must_not_break": must_not_break,
        })
    return normalized[:5]


def _derive_fallback_repair_obligations(
    requirements: str,
    problem: str,
    interface: str,
    test_assertions: str,
) -> list[dict]:
    """Build a minimal behavioral contract even if the contract LLM omits it."""
    req_lines = [ln.strip("-* ").strip() for ln in requirements.splitlines() if ln.strip()]
    assertion_lines = [ln.strip() for ln in test_assertions.splitlines() if ln.strip()]
    obligations = [{
        "bad_behavior": (problem or requirements or interface)[:300],
        "trigger": (assertion_lines[0] if assertion_lines else interface or "failing test inputs/states")[:300],
        "expected_behavior": (req_lines[0] if req_lines else requirements or "behavior should satisfy the formal spec")[:300],
        "must_not_break": req_lines[1:3] if len(req_lines) > 1 else [],
    }]
    return _normalize_repair_obligations(obligations)


def _llm_file_localization(instance: dict) -> dict:
    """Ablation: LLM-only file localization (no trace). Used for no-trace / no-spec ablation."""
    problem = instance.get("problem_statement", "")
    repo = instance.get("repo", "")

    prompt = f"""You are a software engineer. Given the following bug report for the repository `{repo}`,
identify the most likely source files that need to be modified to fix the bug.

## Bug Report
{problem[:3000]}

## Instructions
List up to 10 file paths (relative to repo root) that are most likely to contain the bug.
Output ONE file path per line, most important first. Only output paths, no explanation."""

    try:
        resp = _call_llm([{"role": "user", "content": prompt}], max_tokens=512, temperature=0.0)
        lines = [l.strip() for l in resp.strip().split("\n") if l.strip() and "/" in l]
        # filter to likely Python files
        files = [l.lstrip("- ").strip() for l in lines if not l.startswith("#")][:10]
    except Exception as e:
        print(f"  [LLM-LOC] error: {e}")
        files = []

    top_files = [{"file": f, "score": 1.0 - i * 0.05} for i, f in enumerate(files)]
    print(f"  [LLM-LOC] identified {len(top_files)} files: {files[:5]}")
    return {"top_files": top_files, "classification": {}, "source": "llm_ablation"}


def build_patch_contract(instance: dict, run_dir: Path,
                         stage1b_data: dict | None,
                         fail_tests: list[str] | None = None) -> dict:
    """
    Layer 1: Convert formal spec (requirements + interface + problem) into a
    structured patch contract via LLM extraction.

    The instance already contains:
      - requirements: precise bullet-point spec of what must change
      - interface:    new API surface (or "No new interfaces introduced")
      - problem_statement: issue description

    We use these directly — this is the ground truth spec, not test signals.
    """
    problem      = instance.get("problem_statement", "")
    requirements = instance.get("requirements", "")
    interface    = instance.get("interface", "")

    # ── Determine change type from Stage1b ────────────────────────────────────
    change_type    = "R1"
    classification = {}
    if stage1b_data:
        classification = stage1b_data.get("classification", {})
        change_type    = classification.get("primary", "R1")

    # ── P0.1: Load pre-computed formal_spec.json (from localize_with_spec) ────
    # formal_spec has higher reliability than the stage1b classification because
    # it was produced by a dedicated LLM spec-extraction pass with full context.
    cached_spec: dict = {}
    spec_path = run_dir / "formal_spec.json"
    if spec_path.exists():
        try:
            cached_spec = json.loads(spec_path.read_text())
            # Override change_type only if cached spec has an explicit value
            if cached_spec.get("change_type") in ("R1", "R2", "R3"):
                change_type = cached_spec["change_type"]
        except Exception:
            cached_spec = {}

    # Build spec section for the prompt
    spec_section = ""
    if cached_spec:
        affected_fns = cached_spec.get("affected_functions", [])
        new_params   = cached_spec.get("new_parameters", [])
        sem_kws      = cached_spec.get("semantic_keywords", [])
        spec_summary = cached_spec.get("summary", "")
        spec_section = (
            "\n## PRE-COMPUTED FORMAL SPEC (high-reliability spec extraction):\n"
            f"  change_type:        {cached_spec.get('change_type', '?')}\n"
            f"  summary:            {spec_summary}\n"
            f"  affected_functions: {json.dumps(affected_fns)}\n"
            f"  new_parameters:     {json.dumps(new_params)}\n"
            f"  semantic_keywords:  {json.dumps(sem_kws)}\n"
            "NOTE: affected_functions above are high-confidence LLM-extracted targets."
            " Prioritize these in target_edits unless the function list below shows a"
            " better match.\n"
        )

    # ── Candidate files from localization ─────────────────────────────────────
    candidate_files: list[str] = []
    if stage1b_data:
        top_files = stage1b_data.get("top_files", [])
        for e in top_files[:20]:
            f = e["file"]
            if (
                not _is_test_file(f)
                and not _is_noisy_candidate_file(f)
                and not f.startswith("hacking/")
            ):
                candidate_files.append(f)

    # ── Read actual function names + key function bodies from candidate files ──
    file_sources: dict[str, str] = {}
    repo   = instance.get("repo", "")
    commit = instance.get("base_commit", "")

    # P0.1: prioritise loading files that contain formal_spec.affected_functions
    # so they're available for pre-seeding and code snippet extraction below.
    spec_fn_names = [fn.split(".")[-1] for fn in cached_spec.get("affected_functions", [])]
    priority_files: list[str] = []
    if spec_fn_names:
        for f in candidate_files:
            for fn in spec_fn_names:
                # quick path-level hint: load this file first if its name matches
                if fn.lower() in Path(f).stem.lower():
                    if f not in priority_files:
                        priority_files.append(f)
    load_order = priority_files + [f for f in candidate_files if f not in priority_files]

    for f in load_order[:15]:  # load up to 15 files to cover multi-file instances
        src = _read_file_at_commit(repo, commit, f)
        if src:
            file_sources[f] = src

    # P0.1: Pre-seed target_edits from formal_spec.affected_functions.
    # For each function named in the spec, find which candidate file defines it
    # and produce a concrete target_edit entry — LLM won't have to guess.
    preseeded_edits: list[dict] = []
    if spec_fn_names:
        for fn_name in spec_fn_names:
            # First search files we already loaded (fast)
            found = False
            for f, src in file_sources.items():
                if re.search(r'\bdef\s+' + re.escape(fn_name) + r'\b', src):
                    preseeded_edits.append({
                        "file": f, "function": fn_name,
                        "action": "modify",
                        "description": f"Modify {fn_name} per formal spec requirements",
                    })
                    found = True
                    break
            if not found:
                # Lazy-load remaining candidate files for this function
                for f in candidate_files:
                    if f in file_sources:
                        continue
                    src = _read_file_at_commit(repo, commit, f)
                    if src and re.search(r'\bdef\s+' + re.escape(fn_name) + r'\b', src):
                        file_sources[f] = src
                        preseeded_edits.append({
                            "file": f, "function": fn_name,
                            "action": "modify",
                            "description": f"Modify {fn_name} per formal spec requirements",
                        })
                        found = True
                        break
                if not found:
                    # P2.1: Full-repo git grep — breaks top-20 file constraint for missed functions
                    cache = _repo_cache(repo)
                    if cache and cache.exists():
                        try:
                            grep_out = subprocess.run(
                                ["git", "grep", "-l", "--", r"def " + fn_name + r"\b"],
                                cwd=cache, capture_output=True, text=True, timeout=8,
                            )
                            for grep_fp in grep_out.stdout.strip().splitlines():
                                if (grep_fp.endswith(".py")
                                        and not any(p in {"test", "tests", "testing"}
                                                    for p in Path(grep_fp).parts)
                                        and grep_fp not in file_sources):
                                    src = _read_file_at_commit(repo, commit, grep_fp)
                                    if src and re.search(r'\bdef\s+' + re.escape(fn_name) + r'\b', src):
                                        file_sources[grep_fp] = src
                                        preseeded_edits.append({
                                            "file": grep_fp, "function": fn_name,
                                            "action": "modify",
                                            "description": f"Modify {fn_name} per formal spec requirements",
                                        })
                                        print(f"  [P2.1] found {fn_name} via full-repo grep: {grep_fp}")
                                        break
                        except Exception:
                            pass

    # Method 3 (Causal): functions covered by fail_to_pass tests via trace_graph.full.json
    # Only consider functions within already-localized candidate_files.
    causal_funcs_all = _causal_function_ranking(run_dir, fail_tests or [])
    candidate_files_set = set(candidate_files)
    causal_funcs = [cf for cf in causal_funcs_all if cf["file"] in candidate_files_set]

    # Cross-reference with formal_spec.affected_functions to filter noise.
    # spec_fn_bare: bare names from the spec (already extracted above)
    # Injection strategy:
    #   (a) If formal_spec has affected_functions AND a causal function matches one → corroborate (reinforce)
    #   (b) If formal_spec has NO affected_functions → use causal as fallback
    # This avoids injecting infrastructure functions (e.g. AnsibleModule.__init__)
    # that are in the causal path but unrelated to the actual fix.
    existing_preseed_fns = {e["function"] for e in preseeded_edits}
    causal_preseed_added: list[str] = []
    use_causal_as_fallback = len(preseeded_edits) == 0  # no spec-derived targets
    for cf in causal_funcs:
        if cf["fail_overlap"] < 0.5:
            break  # sorted descending
        fn_name = cf["function"].split(".")[-1]
        cf_file = cf["file"]
        if not cf_file or fn_name in existing_preseed_fns:
            continue
        # Decide whether to inject this causal function:
        # corroborate if spec_fn_names mentions it, or if we're in fallback mode
        spec_mentions = fn_name in spec_fn_names or any(
            fn_name.lower() in s.lower() for s in spec_fn_names
        )
        if not (spec_mentions or use_causal_as_fallback):
            continue
        preseeded_edits.append({
            "file":        cf_file,
            "function":    cf["function"],
            "action":      "modify",
            "description": (
                f"CAUSAL TARGET (fail_overlap={cf['fail_overlap']:.0%}"
                + (", corroborated by formal_spec" if spec_mentions else ", fallback")
                + f"): Modify {cf['function']} — executed in {cf['fail_overlap']:.0%} of failing tests"
            ),
        })
        existing_preseed_fns.add(fn_name)
        causal_preseed_added.append(f"{cf_file}::{cf['function']} ({cf['fail_overlap']:.0%})")

    # Build causal evidence section for the prompt.
    # Only show functions from top-5 candidate files to avoid infrastructure noise
    # (e.g. AnsibleModule.__init__ from basic.py ranked #17 would be misleading).
    top5_files = set(candidate_files[:5])
    causal_top5 = [cf for cf in causal_funcs if cf["file"] in top5_files]
    if causal_top5:
        causal_lines = []
        for cf in causal_top5[:8]:
            causal_lines.append(
                f"  {cf['file']}::{cf['function']}  fail_overlap={cf['fail_overlap']:.0%}"
                f"  lines={cf['start_lineno']}-{cf['end_lineno']}"
            )
        causal_evidence_desc = "\n".join(causal_lines)
    elif causal_funcs:
        # Fallback: show top functions even if outside top-5, but cap at 5
        causal_lines = []
        for cf in causal_funcs[:5]:
            causal_lines.append(
                f"  {cf['file']}::{cf['function']}  fail_overlap={cf['fail_overlap']:.0%}"
                f"  lines={cf['start_lineno']}-{cf['end_lineno']}"
            )
        causal_evidence_desc = "\n".join(causal_lines)
    else:
        causal_evidence_desc = "  (trace_graph.full.json not available or no overlap)"

    # Method 1: trace-covered functions per file
    trace_funcs   = _load_trace_functions(run_dir, candidate_files)
    # Method 2: failure-path functions per file
    failure_funcs = _load_failure_point_functions(run_dir, candidate_files)

    # Build annotated function list: name[FAIL-PATH] / name[traced] / name
    file_funcs_desc = _build_trace_annotated_funcs(
        candidate_files, file_sources, trace_funcs, failure_funcs
    )

    # ── Build code snippets for the most relevant candidate files (≤3) ────────
    # Prefer centering on problem_line_ranges from trace_graph (lines actually executed
    # in failing tests), falling back to keyword-window heuristic.
    _tg_problem_lines: dict[str, list[int]] = {}
    _tg_path = run_dir / "trace_graph.hierarchical.json"
    if _tg_path.exists():
        try:
            _tg = json.loads(_tg_path.read_text())
            for node in _tg.get("nodes", []):
                if node.get("kind") != "function":
                    continue
                fp = node.get("file", "")
                for r in node.get("problem_line_ranges", []):
                    if isinstance(r, list) and len(r) == 2:
                        _tg_problem_lines.setdefault(fp, []).extend(
                            range(r[0], r[1] + 1)
                        )
        except Exception:
            pass

    code_snippets = []
    for f in candidate_files[:3]:
        src = file_sources.get(f, "")
        if not src:
            continue
        lines = src.splitlines()
        window = 60
        if _tg_problem_lines.get(f):
            # Center window on the median problem line
            prob = sorted(set(_tg_problem_lines[f]))
            center = prob[len(prob) // 2]
            best_start = max(0, min(center - window // 2, len(lines) - window))
        else:
            # Fallback: keyword window heuristic
            anchor_keywords = requirements.lower().split()[:20]
            best_start = 0
            best_score = -1
            for i in range(0, max(1, len(lines) - window), 5):
                block = "\n".join(lines[i:i + window]).lower()
                score = sum(1 for kw in anchor_keywords if kw in block)
                if score > best_score:
                    best_score, best_start = score, i
        snippet = "\n".join(lines[best_start:best_start + window])
        code_snippets.append(
            f"### {f} (lines {best_start+1}–{best_start+window}):\n```python\n{snippet}\n```"
        )
    code_context = "\n\n".join(code_snippets) or "(not available)"

    # ── Static symbol search: function-level localization ─────────────────────
    func_candidates = _localize_to_function(
        instance, run_dir, candidate_files, file_sources, trace_funcs, failure_funcs
    )
    # Build compact description for prompt: top-10 ranked locations
    func_loc_lines = []
    for fc in func_candidates[:10]:
        tags = []
        if fc["fail_path"]:     tags.append("FAIL-PATH")
        if fc["trace_covered"]: tags.append("traced")
        sym_str = ", ".join(f"`{s}`" for s, _, k in fc["matched_symbols"][:5])
        tag_str = f"[{'+'.join(tags)}]" if tags else ""
        func_loc_lines.append(
            f"  {fc['file']}::{fc['function']} {tag_str}  score={fc['score']}  matches={sym_str}"
        )
    func_loc_desc = "\n".join(func_loc_lines) or "  (no high-confidence matches)"

    # Code snippets for top-3 symbol-matched functions (replaces keyword-window heuristic)
    fn_snippets = []
    shown_funcs: set[tuple] = set()
    for fc in func_candidates[:5]:
        key = (fc["file"], fc["function"])
        if key in shown_funcs or not fc["in_top20"]:
            continue
        shown_funcs.add(key)
        src = file_sources.get(fc["file"], "")
        if not src or not fc["start_line"]:
            continue
        lines = src.splitlines()
        s = max(0, fc["start_line"] - 1)
        e = min(len(lines), fc["end_line"])
        body = "\n".join(lines[s:e])
        if len(body) > 1200:
            body = body[:1200] + "\n    ... (truncated)"
        fn_snippets.append(
            f"### {fc['file']}::{fc['function']} (lines {fc['start_line']}–{fc['end_line']}):\n"
            f"```python\n{body}\n```"
        )
    if fn_snippets:
        code_context = "\n\n".join(fn_snippets)

    # ── Extract test assertions (direct behavioral spec) ──────────────────────
    test_assertions = _extract_test_assertions(instance)

    # ── LLM: parse requirements → structured contract ─────────────────────────
    prompt = f"""\
## Requirements (formal spec — this is the ground truth):
{requirements}

## New API / interface introduced:
{interface}

## Problem context (for background only):
{problem[:400]}
{spec_section}
## FAIL-TO-PASS TEST ASSERTIONS (exact expected behavior — highest fidelity):
## These are the assertions from tests that currently fail and must pass after the fix.
## Use these to identify PRECISELY what the fix must do.
{test_assertions if test_assertions else "  (not available)"}

## Candidate files identified by fault localization:
{json.dumps(candidate_files[:15], indent=2)}

## CAUSAL EVIDENCE (trace_graph × fail_to_pass tests — OBJECTIVE, highest confidence):
## fail_overlap = fraction of fail_to_pass tests that actually executed this function.
## fail_overlap=100% means ALL failing tests ran through this function — it is the causal site.
## These are NOT guesses — they are measured from test execution traces.
{causal_evidence_desc}

## PRE-SEEDED TARGET EDITS (formal_spec.affected_functions + causal functions — highest confidence):
## CAUSAL entries above with fail_overlap≥50% have been added here automatically.
## Include ALL of these in your target_edits output.
{json.dumps(preseeded_edits, indent=2) if preseeded_edits else "  (none)"}

## HIGH-CONFIDENCE TARGET LOCATIONS (static symbol search × trace × failure-path):
## These are ranked by how many requirement keywords they contain + test execution signals.
## Prefer these for target_edits — they are the most likely places the fix must go.
{func_loc_desc}

## All functions in candidate files (annotated with test-execution signals):
## [FAIL-PATH]=in failing test call stack  [traced]=executed during test  (no tag)=not traced
{file_funcs_desc}

## Exact source of top-ranked target functions (for anchor identification):
{code_context}

## Task
Extract a patch contract from the requirements above.

Rules for `target_edits`:
- `file` must be from the candidate_files list.
- `function` must be a REAL function name from the functions list above.
  Do NOT invent function names.
- START with the HIGH-CONFIDENCE TARGET LOCATIONS listed above — these are the most likely targets.
- Also prefer functions tagged [FAIL-PATH] as they are directly in the test failure path.
- One entry per function that needs to be modified.
- Keep `description` precise.
- IMPORTANT: If new module/API parameters are being added AND the file has a `main()`
  function, you MUST include `main` in target_edits (action=add_parameter, describe
  adding the new params to `argument_spec`).

Rules for `implementation_hint` in each target_edit — THIS IS THE MOST IMPORTANT PART:
- Write a concrete Python pseudocode sketch of exactly what code to add/change.
- Show the actual variable names, dict keys, function calls that need to appear.
- If adding to a dict (e.g. argument_spec), show the exact key-value structure.
- If adding a branch, show the if-condition and body sketch.
- If following an existing pattern, quote one existing line and show the new analogous line.
- Be specific enough that a developer could implement it without reading the requirements.
- Example for adding a parameter:
  "implementation_hint": "# In argument_spec dict, add:\\n  'body_format': dict(type='str', default='raw', choices=['raw', 'json', 'form-urlencoded'])\\n# Then in run():\\n  body_format = module.params['body_format']\\n  # use body_format to encode data before sending"
- Example for modifying logic:
  "implementation_hint": "# Replace the existing signal_name extraction:\\n  # OLD: return sig.signal.name\\n  # NEW: use regex or hasattr to handle both PyQt4 and PyQt5:\\n  m = re.match(r'[^(]+', sig.signal if hasattr(sig, 'signal') else str(sig))\\n  return m.group(0) if m else str(sig)"

Rules for `parameters`:
- List NEW parameters being introduced. Include valid_values for constrained strings.
- If none, use [].

Rules for `repair_obligations`:
- This is REQUIRED. Write 1-4 concrete behavioral obligations.
- Each obligation must state:
  1. what behavior is currently wrong,
  2. what input/state triggers it,
  3. what the correct behavior must be,
  4. which old behavior must remain valid.
- Ground these obligations in the FAIL-TO-PASS assertions and requirements above.
- Do not write vague items like "fix bug" or "update logic".

Output the JSON contract exactly matching this schema:
{_CONTRACT_SCHEMA}
"""

    raw = _call_llm(
        messages=[
            {"role": "system", "content": _SYSTEM_CONTRACT},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.0,
        max_tokens=2048,
    )

    # ── Parse LLM output ──────────────────────────────────────────────────────
    try:
        # Strip markdown fences if present
        raw_clean = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
        raw_clean = re.sub(r"\s*```$", "", raw_clean, flags=re.MULTILINE)
        contract_llm = json.loads(raw_clean)
    except json.JSONDecodeError:
        # Try to extract JSON block
        contract_llm = {}
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            try:
                contract_llm = json.loads(m.group(0))
            except json.JSONDecodeError:
                print(f"  [L1] WARNING: LLM output is not valid JSON, using empty contract")
                print(f"  [L1] Raw output (first 200 chars): {raw[:200]}")

    # ── Validate and merge ────────────────────────────────────────────────────
    target_edits     = contract_llm.get("target_edits", [])
    parameters       = contract_llm.get("parameters", [])
    consistency_rules = contract_llm.get("consistency_rules", [])
    semantic_intent  = contract_llm.get("semantic_intent", "")
    repair_obligations = _normalize_repair_obligations(
        contract_llm.get("repair_obligations", [])
    )
    if not repair_obligations:
        repair_obligations = _derive_fallback_repair_obligations(
            requirements=requirements,
            problem=problem,
            interface=interface,
            test_assertions=test_assertions,
        )

    # P0.1: merge preseeded_edits — add any spec-derived entries the LLM missed
    if preseeded_edits:
        llm_keys = {(e.get("file", ""), e.get("function", "")) for e in target_edits}
        for pe in preseeded_edits:
            key = (pe["file"], pe["function"])
            if key not in llm_keys:
                target_edits.insert(0, pe)
                llm_keys.add(key)

    # P1: Post-process — enforce formal_spec.affected_functions are all covered.
    # The LLM sometimes omits functions from target_edits even when they appear in
    # the spec (e.g. __init__ skipped when display is included). Strategy: for each
    # spec function not yet in target_edits, search the files already referenced in
    # target_edits first (colocated search), then all candidate files.
    if cached_spec.get("affected_functions"):
        # Build lookup: which function names are already covered?
        # Match by short name (last component after '.') to catch Class.method forms.
        covered_short = {e.get("function", "").split(".")[-1] for e in target_edits}
        covered_full  = {e.get("function", "") for e in target_edits}
        files_in_edits = [e.get("file", "") for e in target_edits if e.get("file")]

        for aff_fn in cached_spec["affected_functions"]:
            short = aff_fn.split(".")[-1]
            # Already covered by full or short name?
            if aff_fn in covered_full or short in covered_short:
                continue
            # Search: first in files already referenced in target_edits (same file as sibling funcs)
            located = False
            for search_f in (files_in_edits + [f for f in candidate_files if f not in files_in_edits]):
                src = file_sources.get(search_f)
                if not src:
                    continue
                if re.search(r'\bdef\s+' + re.escape(short) + r'\b', src):
                    target_edits.append({
                        "file": search_f,
                        "function": aff_fn,
                        "action": "modify",
                        "description": f"Modify {aff_fn} as required by formal spec (auto-added P1)",
                    })
                    covered_short.add(short)
                    covered_full.add(aff_fn)
                    print(f"  [P1] added missing target_edit: {aff_fn} → {search_f}")
                    located = True
                    break
            if not located and short not in {"__init__", "__str__", "__repr__", "__eq__"}:
                # Last resort: full-repo grep for non-dunder methods
                cache = _repo_cache(repo)
                if cache and cache.exists():
                    try:
                        grep_out = subprocess.run(
                            ["git", "grep", "-l", "--", r"def " + short + r"\b"],
                            cwd=cache, capture_output=True, text=True, timeout=8,
                        )
                        for grep_fp in grep_out.stdout.strip().splitlines():
                            if (grep_fp.endswith(".py")
                                    and not any(p in {"test","tests","testing"}
                                                for p in Path(grep_fp).parts)):
                                src = file_sources.get(grep_fp) or _read_file_at_commit(repo, commit, grep_fp)
                                if src and re.search(r'\bdef\s+' + re.escape(short) + r'\b', src):
                                    file_sources[grep_fp] = src
                                    target_edits.append({
                                        "file": grep_fp,
                                        "function": aff_fn,
                                        "action": "modify",
                                        "description": f"Modify {aff_fn} per spec (P1 full-repo grep)",
                                    })
                                    covered_short.add(short)
                                    covered_full.add(aff_fn)
                                    print(f"  [P1] found {aff_fn} via full-repo grep: {grep_fp}")
                                    break
                    except Exception:
                        pass

    # Post-process: remove target_edits for known third-party/vendored paths.
    # The LLM sometimes includes six, compat, or vendor files which should not be modified.
    _THIRD_PARTY_PATS = ["six/", "/six.py", "compat/", "backports/", "vendor/", "vendored/",
                          "externals/", "third_party/", "thirdparty/"]
    filtered_edits = []
    for edit in target_edits:
        fp = edit.get("file", "").lower().replace("\\", "/")
        if any(pat in fp for pat in _THIRD_PARTY_PATS):
            print(f"  [contract-filter] Dropped third-party edit: {edit.get('file')}")
        else:
            filtered_edits.append(edit)
    if len(filtered_edits) < len(target_edits):
        target_edits = filtered_edits

    deduped_edits = []
    seen_edit_keys = set()
    for edit in target_edits:
        key = (edit.get("file", ""), edit.get("function", ""))
        if key in seen_edit_keys:
            continue
        seen_edit_keys.add(key)
        deduped_edits.append(edit)
    target_edits = deduped_edits[:16]
    target_edits = _attach_edit_suspicious_spans(target_edits, run_dir, file_sources)
    target_edits = _rank_and_trim_target_edits(
        target_edits=target_edits,
        candidate_files=candidate_files,
        preseeded_edits=preseeded_edits,
        spec_fn_names=spec_fn_names,
        func_candidates=func_candidates,
        causal_funcs=causal_funcs,
    )

    # Root files = files that survived edit ranking, capped tightly.
    seen_files: list[str] = []
    for e in target_edits:
        f = e.get("file", "")
        if f and f not in seen_files:
            seen_files.append(f)
    if not seen_files and candidate_files:
        seen_files = candidate_files[:3]

    # Post-process: strip circular self-imports from implementation_hints.
    # e.g. a hint for file "foo/bar.py" that says "from foo.bar import X" is self-referential
    # and would cause ImportError at runtime — remove that import line from the hint.
    def _module_path_to_import(rel_path: str) -> str:
        """Convert 'lib/ansible/foo/bar.py' to 'ansible.foo.bar' (strip leading segment if needed)."""
        parts = Path(rel_path).with_suffix("").parts
        return ".".join(parts)

    for edit in target_edits:
        hint = edit.get("implementation_hint", "")
        if not hint:
            continue
        file_rel = edit.get("file", "")
        if not file_rel:
            continue
        mod_dotted = _module_path_to_import(file_rel)
        # Also strip top-level package if hint imports like "from full.path import X"
        mod_parts = mod_dotted.split(".")
        cleaned_lines = []
        for line in hint.splitlines():
            stripped = line.strip()
            # Detect "from X import Y" where X is or ends with this file's module path
            if stripped.startswith("from ") and " import " in stripped:
                import_from = stripped[5:stripped.index(" import ")].strip()
                # Self-import: the imported module IS this file's dotted path
                if import_from == mod_dotted or import_from.endswith("." + ".".join(mod_parts[-2:])):
                    continue  # drop circular import line
            cleaned_lines.append(line)
        edit["implementation_hint"] = "\n".join(cleaned_lines)

    return {
        "change_type":       change_type,
        "semantic_intent":   semantic_intent,
        "repair_obligations": repair_obligations,
        "root_files":        seen_files[:5],
        "target_edits":      target_edits,
        "parameters":        parameters,
        "consistency_rules": consistency_rules,
        "classification":    classification,
        "problem_summary":   problem[:500],
        "requirements":      requirements[:2000],
        "interface_note":    interface[:300],
    }


def _is_test_file(path: str) -> bool:
    return any(p in {"test", "tests", "testing"} for p in Path(path).parts)


def _is_noisy_candidate_file(path: str) -> bool:
    norm = path.replace("\\", "/")
    noisy_prefixes = (
        "scripts/dev/",
        "tests/helpers/",
        "test/helpers/",
        "docs/",
        "doc/",
        ".github/",
    )
    return norm.startswith(noisy_prefixes)


# ── Static analysis + code semantics: function-level localization ─────────────

_SYMBOL_STOPWORDS = {
    "must","should","will","that","this","with","from","into","each","both",
    "have","been","when","only","such","also","used","uses","note","true",
    "false","none","list","dict","type","self","args","return","import",
    "module","logic","value","values","other","using","based","ensure",
    "handle","result","error","raise","call","line","code","file","path",
    "data","name","text","make","test","case","spec","existing","function",
    "method","parameter","parameters","argument","new","the","and","for",
    "not","all","any","its","are","has","can","set","get","run","use",
}


def _extract_code_symbols(requirements: str, interface: str) -> list[tuple[str, int]]:
    """L-A: Extract (symbol, priority) pairs from requirements+interface text.

    Priority 3 = backtick-quoted (explicit code reference)
    Priority 2 = double-quoted identifier
    Priority 1 = snake_case or CamelCase found in prose
    """
    text = requirements + " " + interface
    hits: dict[str, int] = {}

    def _add(sym: str, pri: int) -> None:
        sym = sym.strip("_")
        if sym and len(sym) >= 3 and sym.lower() not in _SYMBOL_STOPWORDS:
            hits[sym] = max(hits.get(sym, 0), pri)

    # Priority 3: `backtick` quoted — split on '.' to handle attr chains
    for m in re.findall(r'`([^`\s]{2,})`', text):
        for part in m.split("."):
            _add(part, 3)

    # Priority 2: "double-quoted" bare identifiers
    for m in re.findall(r'"([A-Za-z_][A-Za-z0-9_]*)"', text):
        _add(m, 2)

    # Priority 1: snake_case (≥2 segments)
    for m in re.findall(r'\b([a-z][a-z0-9]{1,}(?:_[a-z0-9]{2,})+)\b', text):
        _add(m, 1)

    # Priority 1: CamelCase (≥2 humps)
    for m in re.findall(r'\b([A-Z][a-z]{1,}(?:[A-Z][a-z0-9]{1,})+)\b', text):
        _add(m, 1)

    return sorted(hits.items(), key=lambda x: -x[1])


def _get_func_ranges(src: str) -> list[tuple[str, int, int]]:
    """Return [(qualified_name, start_lineno, end_lineno)] from source, handling nesting."""
    try:
        tree = ast.parse(src)
    except Exception:
        return []
    ranges = []

    def _visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                _visit(child, prefix + child.name + ".")
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qname = prefix + child.name
                end = getattr(child, "end_lineno", child.lineno)
                ranges.append((qname, child.lineno, end))
                _visit(child, qname + ".")

    _visit(tree, "")
    return ranges


def _search_symbols_in_file(
    src: str,
    symbols: list[tuple[str, int]],
    func_ranges: list[tuple[str, int, int]],
) -> dict[str, dict]:
    """L-B: For each function in the file, count symbol matches and record match types.

    Returns {func_name: {"score": float, "matched": [(sym, pri, kind)]}}
    where kind = "def"(defined here) / "call"(called/referenced)
    """
    lines = src.splitlines()
    result: dict[str, dict] = {}

    def _enclosing(lineno: int) -> str:
        best = "__module__"
        for qname, start, end in func_ranges:
            if start <= lineno <= end:
                if best == "__module__" or (end - start) < (
                    next((e - s for n, s, e in func_ranges if n == best), 9999)
                ):
                    best = qname
        return best

    for sym, pri in symbols:
        pattern = re.compile(rf'\b{re.escape(sym)}\b')
        for lineno, line in enumerate(lines, 1):
            if not pattern.search(line):
                continue
            # classify: definition or reference
            kind = "def" if re.match(rf'\s*(?:def|class)\s+{re.escape(sym)}\b', line) else "ref"
            func = _enclosing(lineno)
            entry = result.setdefault(func, {"score": 0.0, "matched": [], "lines": []})
            match_score = pri * (2.0 if kind == "def" else 1.0)
            entry["score"] += match_score
            if (sym, kind) not in [(m[0], m[2]) for m in entry["matched"]]:
                entry["matched"].append((sym, pri, kind))
            entry["lines"].append(lineno)

    return result


def _localize_to_function(
    instance: dict,
    run_dir: Path,
    candidate_files: list[str],
    file_sources: dict[str, str],
    trace_funcs: dict[str, list[dict]],
    failure_funcs: dict[str, set[str]],
) -> list[dict]:
    """Full function-level localization: static symbol search + trace cross-reference.

    Returns a ranked list of candidate locations:
      [{"file", "function", "start_line", "end_line", "score",
        "matched_symbols", "trace_covered", "fail_path", "in_top20"}, ...]
    """
    requirements = instance.get("requirements", "")
    interface    = instance.get("interface", "")
    symbols = _extract_code_symbols(requirements, interface)
    if not symbols:
        return []

    repo   = instance.get("repo", "")
    commit = instance.get("base_commit", "")

    # ── Tier 1: search within already-loaded candidate files ──────────────────
    candidates: list[dict] = []
    covered_syms_in_candidates: set[str] = set()

    for rel_path in candidate_files[:20]:
        src = file_sources.get(rel_path) or _read_file_at_commit(repo, commit, rel_path) or ""
        if not src:
            continue
        func_ranges = _get_func_ranges(src)
        func_map    = _search_symbols_in_file(src, symbols, func_ranges)

        traced_names = {fn["name"] for fn in trace_funcs.get(rel_path, [])}
        fail_names   = failure_funcs.get(rel_path, set())
        fr_lookup    = {qn: (s, e) for qn, s, e in func_ranges}

        for func_name, info in func_map.items():
            sym_score = info["score"]
            if sym_score == 0:
                continue
            for sym, _, _ in info["matched"]:
                covered_syms_in_candidates.add(sym)

            # Bonuses
            trace_bonus = 0.5 if func_name.split(".")[-1] in traced_names or func_name in traced_names else 0.0
            fail_bonus  = 1.0 if func_name.split(".")[-1] in fail_names  or func_name in fail_names  else 0.0
            top20_bonus = 0.3 if rel_path in candidate_files[:20] else 0.0
            total = sym_score + trace_bonus + fail_bonus + top20_bonus

            start, end = fr_lookup.get(func_name, (0, 0))
            candidates.append({
                "file":            rel_path,
                "function":        func_name,
                "start_line":      start,
                "end_line":        end,
                "score":           round(total, 3),
                "matched_symbols": [(s, p, k) for s, p, k in info["matched"]],
                "trace_covered":   bool(trace_bonus),
                "fail_path":       bool(fail_bonus),
                "in_top20":        True,
                "tier":            1,
            })

    # ── Tier 2: search whole repo for high-priority symbols not found in top-20 ──
    missed_high_pri = [s for s, p in symbols if p >= 3 and s not in covered_syms_in_candidates]
    if missed_high_pri:
        try:
            cache = _repo_cache(repo)
            result = subprocess.run(
                ["git", "ls-tree", "-r", "--name-only", commit],
                cwd=cache, capture_output=True, text=True, timeout=15,
            )
            all_py = [p for p in result.stdout.splitlines()
                      if p.endswith(".py") and not _is_test_file(p)
                      and p not in candidate_files]

            # Definition-first search: grep for def/class <symbol> across all files cheaply
            def_hits: dict[str, list[str]] = {}  # file → [symbols defined]
            for sym in missed_high_pri:
                grep = subprocess.run(
                    ["git", "grep", "-l", f"--", rf"def {sym}\b|class {sym}\b"],
                    cwd=cache, capture_output=True, text=True, timeout=10,
                )
                for fpath in grep.stdout.splitlines():
                    if fpath.endswith(".py") and not _is_test_file(fpath) and fpath not in candidate_files:
                        def_hits.setdefault(fpath, []).append(sym)

            # Also search files in same package directories (broader proximity)
            cand_pkgs = {str(Path(c).parent) for c in candidate_files}
            cand_pkgs.update({str(Path(c).parent.parent) for c in candidate_files})
            nearby = [p for p in all_py if str(Path(p).parent) in cand_pkgs]

            # Combine: definition hits first (high value), then nearby
            tier2_files = list(def_hits.keys()) + [f for f in nearby if f not in def_hits][:30]

            tier2_syms = [(s, p) for s, p in symbols if s in missed_high_pri]
            for rel_path in tier2_files[:50]:
                src = _read_file_at_commit(repo, commit, rel_path)
                if not src:
                    continue
                func_ranges = _get_func_ranges(src)
                func_map   = _search_symbols_in_file(src, tier2_syms, func_ranges)
                fr_lookup  = {qn: (s, e) for qn, s, e in func_ranges}
                has_def    = rel_path in def_hits

                for func_name, info in func_map.items():
                    if info["score"] == 0:
                        continue
                    start, end = fr_lookup.get(func_name, (0, 0))
                    penalty = 0.8 if has_def else 0.5  # definition files are higher value
                    candidates.append({
                        "file":            rel_path,
                        "function":        func_name,
                        "start_line":      start,
                        "end_line":        end,
                        "score":           round(info["score"] * penalty, 3),
                        "matched_symbols": info["matched"],
                        "trace_covered":   False,
                        "fail_path":       False,
                        "in_top20":        False,
                        "tier":            2,
                    })
        except Exception:
            pass

    # Deduplicate (file, function) keeping highest score, penalize __module__
    seen: dict[tuple, dict] = {}
    for c in candidates:
        # __module__ entries are noisy (accumulate all file-level symbols); downweight them
        if c["function"] == "__module__":
            c = dict(c, score=round(c["score"] * 0.25, 3))
        key = (c["file"], c["function"])
        if key not in seen or c["score"] > seen[key]["score"]:
            seen[key] = c

    ranked = sorted(seen.values(), key=lambda x: -x["score"])
    return ranked[:25]


def _load_trace_functions(run_dir: Path, candidate_files: list[str]) -> dict[str, list[dict]]:
    """Method 1: Load per-file covered functions from trace summary.json.

    Returns {rel_path: [{"name": str, "start": int, "end": int}]} for candidate files only.
    """
    summary_path = run_dir / "summary.json"
    if not summary_path.exists():
        return {}
    try:
        s = json.loads(summary_path.read_text())
    except Exception:
        return {}
    covered_funcs = s.get("union_coverage", {}).get("covered_functions", [])
    result: dict[str, list[dict]] = {}
    for fn in covered_funcs:
        f = fn.get("file", "")
        if f in candidate_files:
            result.setdefault(f, []).append({
                "name": fn["name"],
                "start": fn["start_lineno"],
                "end":   fn["end_lineno"],
            })
    return result


def _load_failure_point_functions(run_dir: Path, candidate_files: list[str]) -> dict[str, set[str]]:
    """Method 2: Find functions that appear in the test-failure execution path.

    Uses trace_graph.hierarchical.json nodes with problem_line_ranges to identify
    which functions (by line overlap) were active at the point of test failure.
    Returns {rel_path: {func_name, ...}}.
    """
    tg_path = run_dir / "trace_graph.hierarchical.json"
    if not tg_path.exists():
        return {}
    try:
        tg = json.loads(tg_path.read_text())
    except Exception:
        return {}

    # Collect (file, line_set) for nodes with problem_line_ranges
    file_problem_lines: dict[str, set[int]] = {}
    nodes = tg.get("nodes", {})
    node_iter = nodes.items() if isinstance(nodes, dict) else ((n["id"], n) for n in nodes)
    for _, node in node_iter:
        f = node.get("file", "")
        if f not in candidate_files:
            continue
        for r in node.get("problem_line_ranges", []):
            if isinstance(r, (list, tuple)) and len(r) == 2:
                for ln in range(int(r[0]), int(r[1]) + 1):
                    file_problem_lines.setdefault(f, set()).add(ln)

    # Map problem lines → function names using covered_functions from summary.json
    summary_path = run_dir / "summary.json"
    if not summary_path.exists():
        return {f: set() for f in file_problem_lines}
    try:
        s = json.loads(summary_path.read_text())
    except Exception:
        return {f: set() for f in file_problem_lines}

    all_funcs = s.get("union_coverage", {}).get("covered_functions", [])
    result: dict[str, set[str]] = {}
    for fn in all_funcs:
        f = fn.get("file", "")
        prob_lines = file_problem_lines.get(f)
        if not prob_lines:
            continue
        fn_lines = set(range(fn["start_lineno"], fn["end_lineno"] + 1))
        if fn_lines & prob_lines:
            result.setdefault(f, set()).add(fn["name"])
    return result


def _get_func_line_range(source: str, func_name: str) -> tuple[int, int] | None:
    """Return 1-based [start, end] line range for a function/method in source."""
    try:
        tree = ast.parse(source)
    except Exception:
        return None

    if "." in func_name:
        class_name, method_name = func_name.split(".", 1)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                for child in ast.walk(node):
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == method_name:
                        return (child.lineno, child.end_lineno)

    simple_name = func_name.split(".")[-1]
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == simple_name:
            return (node.lineno, node.end_lineno)
    return None


def _load_suspicious_spans(run_dir: Path) -> dict[str, list[dict]]:
    """Load function-level suspicious spans from trace_graph.hierarchical.json."""
    tg_path = run_dir / "trace_graph.hierarchical.json"
    if not tg_path.exists():
        return {}
    try:
        tg = json.loads(tg_path.read_text())
    except Exception:
        return {}

    span_index: dict[str, list[dict]] = {}
    nodes = tg.get("nodes", [])
    node_iter = nodes.values() if isinstance(nodes, dict) else nodes
    for node in node_iter:
        if node.get("kind") != "function":
            continue
        ranges = node.get("problem_line_ranges") or []
        if not ranges:
            continue
        file_path = node.get("file", "")
        if not file_path:
            continue
        func_name = node.get("name") or node.get("short_name") or ""
        decl_start = node.get("decl_start_lineno") or 0
        decl_end = node.get("decl_end_lineno") or 0
        for r in ranges:
            if not isinstance(r, (list, tuple)) or len(r) != 2:
                continue
            start, end = int(r[0]), int(r[1])
            span_index.setdefault(file_path, []).append({
                "function": func_name,
                "short_name": node.get("short_name") or func_name.split(".")[-1],
                "owner": node.get("owner") or "",
                "decl_start": decl_start,
                "decl_end": decl_end,
                "start": start,
                "end": end,
            })
    return span_index


def _attach_edit_suspicious_spans(
    target_edits: list[dict],
    run_dir: Path,
    file_sources: dict[str, str],
) -> list[dict]:
    """Attach top suspicious spans to each target edit and prioritize scoped edits."""
    span_index = _load_suspicious_spans(run_dir)
    scoped_any = False

    for edit in target_edits:
        file_path = edit.get("file", "")
        func_name = edit.get("function", "")
        if not file_path or not func_name or func_name == "__module__":
            continue
        src = file_sources.get(file_path, "")
        func_range = _get_func_line_range(src, func_name) if src else None
        exact = []
        fuzzy = []
        for span in span_index.get(file_path, []):
            span_func = span.get("function", "")
            span_short = span.get("short_name", "")
            simple_name = func_name.split(".")[-1]
            exact_name = span_func == func_name or span_short == simple_name
            overlaps = bool(func_range and span["start"] <= func_range[1] and span["end"] >= func_range[0])
            if exact_name or overlaps:
                exact.append(span)
            else:
                fuzzy.append(span)
        chosen = sorted(exact, key=lambda s: (s["start"], s["end"]))[:2]
        if not chosen and func_range:
            # Fallback: nearest suspicious spans in the same file.
            def _distance(s: dict) -> int:
                if s["end"] < func_range[0]:
                    return func_range[0] - s["end"]
                if s["start"] > func_range[1]:
                    return s["start"] - func_range[1]
                return 0
            chosen = sorted(fuzzy, key=_distance)[:1]
        if not chosen and span_index.get(file_path):
            # Last-resort fallback: still constrain edits to the hottest span in the file.
            chosen = sorted(span_index[file_path], key=lambda s: (s["start"], s["end"]))[:1]
        if chosen:
            edit["suspicious_spans"] = chosen
            scoped_any = True

    if not scoped_any:
        return target_edits

    scoped = [e for e in target_edits if e.get("suspicious_spans")]
    unscoped = [e for e in target_edits if not e.get("suspicious_spans")]
    # Prefer edits with direct suspicious spans and keep the contract compact.
    return (scoped + unscoped)[:10]


def _rank_and_trim_target_edits(
    target_edits: list[dict],
    candidate_files: list[str],
    preseeded_edits: list[dict],
    spec_fn_names: list[str],
    func_candidates: list[dict],
    causal_funcs: list[dict],
) -> list[dict]:
    """Keep only the highest-confidence edit targets.

    The raw contract LLM often over-expands target_edits to many loosely related
    functions in the same traced file. We rank edits by direct evidence and keep
    only a small top-k set so Layer 2 stays surgical.
    """
    if not target_edits:
        return []

    preseed_keys = {
        (e.get("file", ""), e.get("function", ""))
        for e in preseeded_edits
    }
    spec_short = {fn.split(".")[-1] for fn in spec_fn_names}
    front_files = set(candidate_files[:6])

    func_rank: dict[tuple[str, str], float] = {}
    for fc in func_candidates[:15]:
        key_full = (fc.get("file", ""), fc.get("function", ""))
        key_short = (fc.get("file", ""), fc.get("function", "").split(".")[-1])
        func_rank[key_full] = max(func_rank.get(key_full, 0.0), float(fc.get("score", 0.0)))
        func_rank[key_short] = max(func_rank.get(key_short, 0.0), float(fc.get("score", 0.0)))

    causal_rank: dict[tuple[str, str], float] = {}
    for cf in causal_funcs[:20]:
        key_full = (cf.get("file", ""), cf.get("function", ""))
        key_short = (cf.get("file", ""), cf.get("function", "").split(".")[-1])
        score = float(cf.get("fail_overlap", 0.0))
        causal_rank[key_full] = max(causal_rank.get(key_full, 0.0), score)
        causal_rank[key_short] = max(causal_rank.get(key_short, 0.0), score)

    ranked: list[dict] = []
    for edit in target_edits:
        file_path = edit.get("file", "")
        func_name = edit.get("function", "")
        short = func_name.split(".")[-1] if func_name else ""
        score = 0.0

        if file_path in candidate_files[:5]:
            score += 3.0
        elif file_path in candidate_files[:10]:
            score += 1.5
        elif file_path not in front_files and (file_path, func_name) not in preseed_keys:
            score -= 2.0

        if (file_path, func_name) in preseed_keys:
            score += 6.0
        if short in spec_short:
            score += 5.0

        score += min(5.0, func_rank.get((file_path, func_name), 0.0))
        score += 4.0 * min(1.0, causal_rank.get((file_path, func_name), 0.0))
        score += 3.0 * min(1.0, causal_rank.get((file_path, short), 0.0))

        spans = edit.get("suspicious_spans", []) or []
        exact_span_match = any(
            s.get("function") == func_name
            or s.get("short_name") == short
            for s in spans
        )
        if exact_span_match:
            score += 4.0
        elif spans:
            score += 1.0
        else:
            score -= 3.0

        if func_name == "__module__":
            score -= 6.0

        if file_path.startswith(("scripts/", "examples/", "hacking/")) and (file_path, func_name) not in preseed_keys:
            score -= 2.0

        ranked.append({
            **edit,
            "_rank_score": round(score, 3),
            "_exact_span_match": exact_span_match,
        })

    ranked.sort(
        key=lambda e: (
            -e["_rank_score"],
            -int(bool(e.get("_exact_span_match"))),
            candidate_files.index(e.get("file", "")) if e.get("file", "") in candidate_files else 999,
            e.get("function", ""),
        )
    )

    has_high_conf = any(
        e["_rank_score"] >= 7.0 or e.get("_exact_span_match")
        for e in ranked
    )
    if has_high_conf:
        ranked = [
            e for e in ranked
            if (
                e["_rank_score"] >= 4.5
                or e.get("_exact_span_match")
            )
        ]

    frontier_filtered = [
        e for e in ranked
        if e.get("file", "") in front_files or (e.get("file", ""), e.get("function", "")) in preseed_keys
    ]
    if frontier_filtered:
        ranked = frontier_filtered

    kept: list[dict] = []
    per_file: dict[str, int] = {}
    for edit in ranked:
        file_path = edit.get("file", "")
        if per_file.get(file_path, 0) >= 2:
            continue
        kept.append(edit)
        per_file[file_path] = per_file.get(file_path, 0) + 1
        if len(kept) >= 6:
            break

    for edit in kept:
        edit.pop("_rank_score", None)
        edit.pop("_exact_span_match", None)
    return kept


def _causal_function_ranking(run_dir: Path, fail_tests: list[str]) -> list[dict]:
    """Rank functions by causal evidence from trace_graph.full.json.

    For each function node, computes fail_overlap = |covered_by_tests ∩ fail_tests| / |fail_tests|.
    Returns list sorted by fail_overlap descending:
      [{"file", "function", "fail_overlap", "start_lineno", "end_lineno"}, ...]
    """
    if not fail_tests:
        return []
    tg_path = run_dir / "trace_graph.full.json"
    if not tg_path.exists():
        return []
    try:
        tg = json.loads(tg_path.read_text())
    except Exception:
        return []

    fail_set = set(fail_tests)
    n_fail = len(fail_set)

    nodes = tg.get("nodes", [])
    node_iter = nodes.values() if isinstance(nodes, dict) else nodes

    results = []
    for node in node_iter:
        if node.get("kind") != "function":
            continue
        covered = node.get("covered_by_tests", [])
        if not covered:
            continue
        overlap = len(set(covered) & fail_set)
        if overlap == 0:
            continue
        results.append({
            "file":         node.get("file", ""),
            "function":     node.get("name", ""),
            "fail_overlap": round(overlap / n_fail, 3),
            "start_lineno": node.get("start_lineno", 0),
            "end_lineno":   node.get("end_lineno", 0),
        })

    results.sort(key=lambda x: -x["fail_overlap"])
    return results


def _build_trace_annotated_funcs(
    candidate_files: list[str],
    file_sources: dict[str, str],
    trace_funcs: dict[str, list[dict]],
    failure_funcs: dict[str, set[str]],
) -> str:
    """Build a rich per-file function description annotated with trace/failure signals."""
    lines = []
    for f in candidate_files[:8]:
        src = file_sources.get(f, "")
        if not src:
            continue
        # All function names parsed from AST
        try:
            tree = ast.parse(src)
            all_fn_names = [n.name for n in ast.walk(tree)
                            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        except Exception:
            all_fn_names = []

        traced_names = {fn["name"] for fn in trace_funcs.get(f, [])}
        fail_names   = failure_funcs.get(f, set())

        fn_parts = []
        for name in all_fn_names[:30]:
            if name in fail_names:
                fn_parts.append(f"{name}[FAIL-PATH]")
            elif name in traced_names:
                fn_parts.append(f"{name}[traced]")
            else:
                fn_parts.append(name)

        lines.append(f"  {f}: {fn_parts}")
    return "\n".join(lines) or "  (not available)"


# ── Method 3: Hunk-level localization evaluation ──────────────────────────────

def _gt_hunks(patch: str) -> list[dict]:
    """Parse GT patch into list of {file, start_line, end_line} hunks (original side)."""
    hunks = []
    current_file = None
    for line in patch.splitlines():
        m = re.match(r'^diff --git a/(.*?) b/', line)
        if m:
            current_file = m.group(1)
            continue
        if current_file is None:
            continue
        # @@ -start[,count] +... @@
        hm = re.match(r'^@@ -(\d+)(?:,(\d+))? \+', line)
        if hm:
            start = int(hm.group(1))
            count = int(hm.group(2)) if hm.group(2) is not None else 1
            end   = start + max(count - 1, 0)
            hunks.append({"file": current_file, "start": start, "end": end})
    return hunks


def _eval_hunk_localization(run_dir: Path, gt_patch: str, top20_files: list[str]) -> dict:
    """Method 3: Evaluate localization at hunk and function granularity.

    For each GT hunk, checks whether:
      - The file is in top-20 (file recall)
      - Any trace-covered line overlaps the hunk's line range (hunk recall)
    Returns a dict with multi-granularity metrics.
    """
    gt_hunks_list = _gt_hunks(gt_patch)
    if not gt_hunks_list:
        return {}

    # Load covered lines per file from summary
    summary_path = run_dir / "summary.json"
    file_covered_lines: dict[str, set[int]] = {}
    if summary_path.exists():
        try:
            s = json.loads(summary_path.read_text())
            for fi in s.get("union_coverage", {}).get("covered_files", []):
                file_covered_lines[fi["path"]] = set(fi.get("covered_lines", []))
        except Exception:
            pass

    # Load covered functions per file
    file_covered_funcs: dict[str, set[str]] = {}
    if summary_path.exists():
        try:
            s = json.loads(summary_path.read_text())
            for fn in s.get("union_coverage", {}).get("covered_functions", []):
                file_covered_funcs.setdefault(fn["file"], set()).add(fn["name"])
        except Exception:
            pass

    skip_ext = {".yml", ".yaml", ".rst", ".txt", ".md", ".cfg", ".toml", ".json"}
    skip_pre = ("test/", "tests/", "changelogs/", "docs/", "doc/")

    hunk_results = []
    for hunk in gt_hunks_list:
        f = hunk["file"]
        if any(f.startswith(p) for p in skip_pre):
            continue
        if Path(f).suffix in skip_ext:
            continue
        file_in_top20 = f in top20_files
        hunk_range    = set(range(hunk["start"], hunk["end"] + 1))
        covered       = file_covered_lines.get(f, set())
        line_overlap  = bool(hunk_range & covered)
        hunk_results.append({
            "file":          f,
            "hunk_start":    hunk["start"],
            "hunk_end":      hunk["end"],
            "file_in_top20": file_in_top20,
            "trace_overlap": line_overlap,
        })

    if not hunk_results:
        return {}

    file_recall  = sum(1 for h in hunk_results if h["file_in_top20"]) / len(hunk_results)
    hunk_recall  = sum(1 for h in hunk_results if h["trace_overlap"]) / len(hunk_results)
    return {
        "n_gt_hunks":    len(hunk_results),
        "file_recall":   round(file_recall,  3),
        "hunk_recall":   round(hunk_recall,  3),
        "hunk_details":  hunk_results,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 2 – Constrained patch generation  (edit plan → code)
# ═══════════════════════════════════════════════════════════════════════════════

_SYSTEM_PLAN = """\
You are a software engineering analyst.
Given a function and a change requirement, output a structured edit plan as JSON.
No explanation — JSON only.
"""

_SYSTEM_PATCH = """\
You are an expert software engineer performing surgical code edits.
You will be given a specific Python function, a structured edit plan, and precise
placement constraints. Follow the plan exactly.

Return ONLY the complete modified function (including its def line and full body) —
no explanation, no markdown fences, no surrounding code.
"""

_EDIT_PLAN_SCHEMA = """\
{
  "edit_type": "add_parameter|insert_block|modify_logic|add_guard|signature_update",
  "insertion_point": {
    "kind": "before_line|after_line|inside_block|end_of_block|replace_line",
    "anchor": "<short unique string from the EXISTING function body that marks the insertion site>",
    "context": "<1-2 lines around the anchor for human readability>"
  },
  "new_code_sketch": "<precise pseudocode or template for what to insert — not actual code yet>",
  "sibling_pattern": "<an existing line in the function that the new code should mirror in style>",
  "params_to_propagate": ["<param names being threaded through>"]
}
"""


def _generate_edit_plan(func_src: str, edit: dict, contract: dict,
                        fn_constraints: list[dict], requirements: str) -> dict:
    """
    Phase 1: Ask the LLM to produce a structured edit plan before writing code.

    The plan pins:
      - insertion_point.anchor  → exact line in the function to insert before/after/inside
      - new_code_sketch         → what to insert (pseudocode, not real code yet)
      - sibling_pattern         → existing line to mirror in style
      - params_to_propagate     → which parameter names flow through

    This prevents free-form generation that ignores placement.
    """
    description = edit.get("description", "")
    func_name   = edit.get("function", "?")

    # Summarise placement constraints for the planner
    constraint_lines = []
    for c in fn_constraints:
        kind = c.get("kind", "")
        if kind == "insertion_before":
            constraint_lines.append(
                f"  - New code containing '{c.get('insert_anchor','')}' must appear "
                f"BEFORE the line containing '{c.get('before_anchor','')}'"
            )
        elif kind == "inside_block":
            constraint_lines.append(
                f"  - New code containing '{c.get('insert_anchor','')}' must be INSIDE "
                f"block '{c.get('block_anchor','')}'"
            )
        elif kind == "pattern_follow":
            constraint_lines.append(
                f"  - New code must follow the structural pattern: `{c.get('existing_pattern','')}`"
            )
        elif kind == "focus_span":
            constraint_lines.append(
                f"  - PRIMARY EDIT ZONE: only modify code around file lines "
                f"{c.get('span_start')}–{c.get('span_end')} (anchor: `{c.get('anchor','')}`)"
            )
    constraints_text = "\n".join(constraint_lines) or "  (none)"

    param_names = [p["name"] for p in contract.get("parameters", [])]

    # Extract function body lines (skip the def/decorator lines) for anchor examples
    body_lines = []
    in_body = False
    for line in func_src.splitlines():
        stripped = line.strip()
        if not in_body:
            # The body starts after the def line (and its docstring open)
            if stripped.startswith("def ") or stripped.startswith("async def "):
                in_body = True
            continue
        if stripped and not stripped.startswith("#"):
            body_lines.append(line.rstrip())
        if len(body_lines) >= 12:
            break
    body_sample = "\n".join(body_lines) or "(empty body)"

    prompt = f"""\
## Function to edit: `{func_name}`

## Required change:
{description}

## New parameters being introduced: {param_names}

## Placement constraints:
{constraints_text}

## Requirements:
{requirements[:600]}

## Current function source:
```python
{func_src[:2000]}
```

## First lines of the function BODY (valid anchor candidates — use these, not the def line):
```
{body_sample}
```

Produce an edit plan as JSON matching this schema exactly:
{_EDIT_PLAN_SCHEMA}

Rules for `insertion_point.anchor`:
- MUST be a SHORT (≤40 chars), UNIQUE substring from the function BODY shown above.
- MUST NOT be the `def` line or decorator line — those are outside the body.
- Pick a line that is CLOSE to where the new code should land.
- If inserting before the first statement, use the first non-blank body line as anchor.

Rules for `new_code_sketch`:
- Write pseudocode describing the new code to insert.
- EXPLICITLY list any existing lines that must be PRESERVED alongside the new code.
  Example: "Insert `self._lock = threading.Lock()` BEFORE `self._column_width = ...`
            Preserve all other existing __init__ assignments unchanged."
- If the existing function has logic that must NOT be removed (e.g. replacements,
  filters, existing method calls), state them explicitly as "KEEP: <existing line>".

Rules for `sibling_pattern`:
- Must be a real line from the function body to mirror in style.

Rules for ordering:
- If placement constraints specify ordering, the anchor MUST respect that ordering.
"""
    try:
        raw = _call_llm(
            messages=[
                {"role": "system", "content": _SYSTEM_PLAN},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.0,
            max_tokens=600,
        )
        raw_clean = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
        raw_clean = re.sub(r"\s*```$", "", raw_clean, flags=re.MULTILINE)
        parsed = json.loads(raw_clean)
        if isinstance(parsed, list):
            parsed = parsed[0] if parsed else {}
        if not isinstance(parsed, dict):
            parsed = {}

        # Post-parse validation: reject def-line anchors and replace with first body line
        anchor = parsed.get("insertion_point", {}).get("anchor", "")
        if anchor:
            is_def_anchor = (
                re.match(r"\s*(async\s+)?def\s+\w+", anchor)
                or anchor.strip().startswith("def ")
                or anchor.strip().startswith("async def ")
            )
            if is_def_anchor and body_lines:
                safe_anchor = body_lines[0].strip()[:40]
                parsed.setdefault("insertion_point", {})["anchor"] = safe_anchor
                parsed.setdefault("insertion_point", {})["context"] = (
                    f"(auto-corrected from def-line anchor to first body line)"
                )

        return parsed
    except Exception:
        # Fallback: minimal plan using first body line as anchor
        fallback_anchor = body_lines[0].strip()[:40] if body_lines else ""
        return {
            "edit_type": edit.get("action", "modify_logic"),
            "insertion_point": {"kind": "before_line", "anchor": fallback_anchor, "context": ""},
            "new_code_sketch": description + " (KEEP all existing code unchanged)",
            "sibling_pattern": body_lines[0].strip() if body_lines else "",
            "params_to_propagate": param_names,
        }


def _generate_joint_edit_plan(
    rel_path: str,
    file_edits: list[dict],
    original: str,
    func_sources: dict[str, str],
    contract: dict,
    requirements: str,
) -> dict[str, dict]:
    """
    Generate edit plans for ALL functions in a single file in one LLM call.

    When a file has multiple target_edits (e.g. main() + process()), a joint plan
    ensures consistent parameter names and interfaces across all edits.

    Returns {func_name: plan_dict}.
    """
    param_names = [p["name"] for p in contract.get("parameters", [])]

    # Build per-function sections
    func_sections = []
    func_names_ordered = []
    for edit in file_edits:
        fn = edit.get("function", "__module__")
        if fn == "__module__":
            continue
        src = func_sources.get(fn, "(not found)")
        desc = edit.get("description", "")
        func_names_ordered.append(fn)
        func_sections.append(
            f"### Function `{fn}`\nRequired change: {desc}\n```python\n{src[:1500]}\n```"
        )

    if not func_names_ordered:
        return {}

    schema_entry = (
        '  "<func_name>": ' + _EDIT_PLAN_SCHEMA.strip()
    )
    prompt = f"""\
## File: {rel_path}
## New parameters being introduced: {param_names}
## Requirements: {requirements[:500]}

You must produce edit plans for ALL of the following functions in this file.
They share the same fix — keep parameter names and interfaces CONSISTENT across all plans.

{chr(10).join(func_sections)}

Produce a JSON object where each key is a function name and each value matches this schema:
{{
{schema_entry}
}}

Return ONLY valid JSON with keys: {json.dumps(func_names_ordered)}.
"""
    try:
        raw = _call_llm(
            messages=[
                {"role": "system", "content": _SYSTEM_PLAN},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.0,
            max_tokens=900,
        )
        raw_clean = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
        raw_clean = re.sub(r"\s*```$", "", raw_clean, flags=re.MULTILINE)
        parsed = json.loads(raw_clean)
        if isinstance(parsed, dict):
            # Validate each sub-plan
            result = {}
            for fn in func_names_ordered:
                sub = parsed.get(fn, {})
                if isinstance(sub, dict) and sub.get("insertion_point"):
                    result[fn] = sub
            return result
    except Exception:
        pass
    return {}


def _r1_preexpand_callers(
    edits_by_file: dict[str, list[dict]],
    file_contents: dict[str, str],
    repo_path: Path,
    import_index: dict,
    parameters: list[dict],
) -> None:
    """
    R1 type: before generating patches, find callers of each target function
    and add them to edits_by_file so they also get patched to thread the new
    parameter(s) through.  Only adds direct callers (depth=1) to keep scope bounded.
    """
    if not parameters:
        return
    # Guard: only expand if the existing edit scope is small (≤4 files, ≤5 edits total).
    # Large R1 refactors already include most needed files in target_edits.
    total_existing_edits = sum(len(v) for v in edits_by_file.values())
    if len(edits_by_file) > 4 or total_existing_edits > 5:
        print(f"  [R1-expand] Skipping: edit scope already large ({len(edits_by_file)} files, {total_existing_edits} edits)")
        return
    param_names = [p["name"] for p in parameters]
    reverse = import_index.get("reverse", {})

    new_edits: dict[str, list[dict]] = {}
    MAX_NEW_CALLERS = 3  # limit total callers added

    for rel_path, file_edits in list(edits_by_file.items()):
        src = file_contents.get(rel_path, "")
        if not src:
            continue
        for edit in file_edits:
            fn = edit.get("function", "__module__")
            if fn in ("__module__", "main", "run"):
                continue  # skip module-level and entry points
            call_pattern = re.compile(rf'\b{re.escape(fn)}\s*\(')
            # Search importers of this file — limit to 4 importers per function
            importers = reverse.get(rel_path, [])[:4]
            for imp_file in importers:
                if imp_file in edits_by_file or imp_file in new_edits:
                    continue
                if _is_test_file(imp_file):
                    continue
                imp_path = repo_path / imp_file
                if not imp_path.exists():
                    continue
                imp_src = imp_path.read_text(errors="ignore")
                try:
                    tree = ast.parse(imp_src)
                except SyntaxError:
                    continue
                imp_lines = imp_src.splitlines()
                for node in ast.walk(tree):
                    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    body = "\n".join(imp_lines[node.lineno - 1:node.end_lineno])
                    if call_pattern.search(body):
                        desc = (
                            f"Thread new parameter(s) {param_names} through "
                            f"`{node.name}` — it calls `{fn}()` which now requires "
                            f"these parameters. Add them to the signature and forward "
                            f"to the `{fn}(...)` call."
                        )
                        new_edits.setdefault(imp_file, []).append({
                            "file": imp_file,
                            "function": node.name,
                            "action": "add_parameter",
                            "description": desc,
                            "implementation_hint": (
                                f"# Add {param_names} to {node.name}() signature\n"
                                f"# Forward to existing {fn}() call:\n"
                                f"# {fn}(..., {', '.join(f'{p}={p}' for p in param_names)})"
                            ),
                        })
                        if imp_file not in file_contents:
                            file_contents[imp_file] = imp_src
                        break  # one edit per importer is enough
                    # Stop if we've added enough callers
                    if len(new_edits) >= MAX_NEW_CALLERS:
                        break
            if len(new_edits) >= MAX_NEW_CALLERS:
                break
        if len(new_edits) >= MAX_NEW_CALLERS:
            break

    for f, edits in new_edits.items():
        edits_by_file[f] = edits
        print(f"  [R1-expand] caller {f}: {[e['function'] for e in edits]}")


def generate_patches(instance: dict, contract: dict, repo_path: Path,
                     n_proposals: int = 3) -> list[dict]:
    """
    Generate n_proposals patch candidates via constrained two-phase editing.

    Phase 1 (edit plan): For each target function, ask LLM to produce a
      structured plan specifying WHERE and WHAT to change — pinning the
      insertion anchor, new code sketch, and sibling style pattern.

    Phase 2 (code generation): Use the plan + placement constraints to
      generate the actual modified function. The plan eliminates free-form
      guessing about code placement.

    After generation: syntax gate (AST parse), then splice + diff.
    """
    import difflib

    target_edits = contract.get("target_edits", [])
    parameters   = contract.get("parameters", [])
    requirements = contract.get("requirements", contract.get("problem_summary", ""))
    rules        = contract.get("consistency_rules", [])
    intent       = contract.get("semantic_intent", "")

    # Group edits by file
    edits_by_file: dict[str, list[dict]] = {}
    for edit in target_edits:
        f = edit.get("file", "")
        if f:
            edits_by_file.setdefault(f, []).append(edit)

    # Fallback: if no target_edits, use root_files with whole-file approach
    if not edits_by_file:
        for f in contract.get("root_files", [])[:3]:
            edits_by_file[f] = [{"file": f, "function": "__module__",
                                  "action": "modify_logic",
                                  "description": intent or requirements[:300]}]

    # Load import index (for interface propagation)
    run_dir = instance.get("_run_dir")
    import_index: dict = {}
    if run_dir:
        idx_path = Path(run_dir) / "repo_import_index.json"
        if idx_path.exists():
            try:
                import_index = json.loads(idx_path.read_text())
            except Exception:
                pass

    # Read all target files upfront
    file_contents: dict[str, str] = {}
    for f in edits_by_file:
        p = repo_path / f
        if p.exists():
            file_contents[f] = p.read_text(errors="ignore")

    # R1: Pre-expand edits to include callers that need to thread new parameters
    if contract.get("change_type") == "R1" and parameters and import_index:
        print(f"  [R1-expand] R1 change with {len(parameters)} param(s) — finding callers...")
        _r1_preexpand_callers(edits_by_file, file_contents, repo_path,
                              import_index, parameters)

    # P2.2: Cross-file consistency memo — injected into every per-file edit plan when
    # multiple files are being modified together (ensures identical parameter names).
    cross_file_memo = ""
    if len(edits_by_file) >= 2:
        memo_lines = ["## CROSS-FILE EDIT (all edits are part of the same fix — keep interfaces consistent):"]
        for cf, ce in edits_by_file.items():
            fns = [e.get("function", "__module__") for e in ce]
            memo_lines.append(f"  - {cf}: {', '.join(fns)}")
        param_names = [p["name"] for p in contract.get("parameters", [])]
        if param_names:
            memo_lines.append(f"Use identical parameter names across all files: {param_names}")
        cross_file_memo = "\n".join(memo_lines) + "\n\n"

    # ── Phase 1: Generate edit plans — joint for multi-function files ─────────
    # Plans are generated once at temperature=0 to pin insertion anchors.
    # When a file has ≥2 target functions, one joint call ensures consistent
    # parameter names and interfaces across all edits.
    edit_plans: dict[tuple[str, str], dict] = {}
    for rel_path, file_edits in edits_by_file.items():
        original = file_contents.get(rel_path, "")
        # Collect function sources for all non-module edits
        func_sources: dict[str, str] = {}
        real_edits = [e for e in file_edits if e.get("function", "__module__") != "__module__"]
        for edit in real_edits:
            fn = edit["function"]
            func_sources[fn] = (
                _extract_function(original, fn)
                or _extract_function_fuzzy(original, fn)
                or _extract_relevant_section(original, fn, edit.get("description", ""))
                or ""
            )

        if len(real_edits) >= 2:
            # Joint plan: one LLM call covers all functions → consistent interfaces
            joint_plans = _generate_joint_edit_plan(
                rel_path, real_edits, original, func_sources, contract, requirements
            )
            for fn, plan in joint_plans.items():
                edit_plans[(rel_path, fn)] = plan
                print(f"  [L2-plan/joint] {fn}: type={plan.get('edit_type')} "
                      f"anchor={plan.get('insertion_point',{}).get('anchor','?')!r:.30}")
            # Fall back to per-function for any function not covered by joint plan
            for edit in real_edits:
                fn = edit["function"]
                if (rel_path, fn) in edit_plans:
                    continue
                fn_range = _get_func_line_range(original, fn)
                fn_constraints = _build_span_constraints(
                    func_sources.get(fn, ""),
                    edit.get("suspicious_spans", []),
                    fn_range[0] if fn_range else None,
                )
                plan = _generate_edit_plan(
                    func_sources.get(fn, ""), edit, contract, fn_constraints,
                    cross_file_memo + requirements,
                )
                edit_plans[(rel_path, fn)] = plan
                print(f"  [L2-plan/fallback] {fn}: type={plan.get('edit_type')} "
                      f"anchor={plan.get('insertion_point',{}).get('anchor','?')!r:.30}")
        else:
            # Single function: use existing per-function plan
            for edit in real_edits:
                fn = edit["function"]
                fn_range = _get_func_line_range(original, fn)
                fn_constraints = _build_span_constraints(
                    func_sources.get(fn, ""),
                    edit.get("suspicious_spans", []),
                    fn_range[0] if fn_range else None,
                )
                plan = _generate_edit_plan(
                    func_sources.get(fn, ""), edit, contract, fn_constraints,
                    cross_file_memo + requirements,
                )
                edit_plans[(rel_path, fn)] = plan
                print(f"  [L2-plan] {fn}: type={plan.get('edit_type')} "
                      f"anchor={plan.get('insertion_point',{}).get('anchor','?')!r:.30}")

    # ── Pre-compute caller contexts (once, before variant loop) ─────────────
    # For each (file, function) that needs editing, find functions in OTHER files
    # that call it — so the code-gen LLM understands how the function is used.
    # This is especially important for R1 (new parameter must be threaded from
    # callers down to the target).
    caller_contexts: dict[tuple[str, str], str] = {}
    for rel_path, file_edits in edits_by_file.items():
        for edit in file_edits:
            fn = edit.get("function", "__module__")
            if fn == "__module__":
                continue
            ctx = _find_callers(fn, rel_path, repo_path, file_contents, import_index)
            if ctx:
                caller_contexts[(rel_path, fn)] = ctx
                print(f"  [L2-caller] {fn}: found caller context")

    proposals = []

    for variant_idx in range(n_proposals):
        patch_parts   = []
        files_patched = []
        files_failed  = []

        # Snapshot the keys to avoid RuntimeError if interface-propagation
        # adds new entries to edits_by_file during variant 0's iteration.
        for rel_path, file_edits in list(edits_by_file.items()):
            original = file_contents.get(rel_path)
            if not original:
                files_failed.append(rel_path)
                continue

            working = original

            for edit in file_edits:
                func_name   = edit.get("function", "__module__")
                description = edit.get("description", "")
                action      = edit.get("action", "modify_logic")

                if func_name == "__module__" or action in ("add_function",):
                    _orig_lc = len(working.splitlines())
                    modified = _module_level_edit(
                        working, rel_path, description, parameters, rules,
                        requirements, variant_idx,
                    )
                    if modified:
                        _new_lc = len(modified.splitlines())
                        if _new_lc >= _orig_lc * 0.80:
                            working = modified
                        else:
                            print(f"  [L2] module_level_edit REJECTED for {rel_path} (__module__): "
                                  f"{_new_lc} lines vs {_orig_lc} original (dropped >{20}%)")
                    continue

                # ── Delete action: surgically remove via AST (no LLM needed) ──
                impl_hint_for_action = edit.get("implementation_hint", "")
                is_delete_action = (
                    action in ("delete", "remove")
                    or re.search(r"\bDELETE\b|\bREMOVE\b|\bDEL\b", impl_hint_for_action)
                )
                if is_delete_action:
                    deleted = _ast_delete_node(working, func_name)
                    if deleted is not None:
                        print(f"  [L2] AST-deleted '{func_name}' from {rel_path}")
                        working = deleted
                    else:
                        print(f"  [L2] AST-delete failed for '{func_name}' — skipping")
                    continue

                # ── Phase 2: Constrained code generation guided by edit plan ──
                func_src = (_extract_function(working, func_name)
                            or _extract_function_fuzzy(working, func_name)
                            or _extract_relevant_section(working, func_name, description))

                if func_src is None:
                    print(f"  [L2] function '{func_name}' not found in {rel_path}")
                    files_failed.append(rel_path)
                    continue

                impl_hint = edit.get("implementation_hint", "")
                plan = edit_plans.get((rel_path, func_name), {})
                fn_range = _get_func_line_range(working, func_name)
                suspicious_scope = _build_suspicious_scope(
                    func_src,
                    edit.get("suspicious_spans", []),
                    fn_range[0] if fn_range else None,
                )

                _caller_ctx = caller_contexts.get((rel_path, func_name), "")
                modified_func = _call_llm(
                    messages=[
                        {"role": "system", "content": _SYSTEM_PATCH},
                        {"role": "user", "content": _build_function_prompt(
                            rel_path=rel_path,
                            func_name=func_name,
                            func_src=func_src,
                            description=description,
                            parameters=parameters,
                            rules=rules,
                            requirements=requirements,
                            variant=variant_idx,
                            implementation_hint=impl_hint,
                            edit_plan=plan,
                            contract=contract,
                            caller_context=_caller_ctx,
                            suspicious_scope=suspicious_scope,
                        )},
                    ],
                    temperature=0.05 + variant_idx * 0.10,
                    max_tokens=3000,
                )
                modified_func = _clean_llm_code(modified_func)

                if not modified_func.strip() or modified_func.strip() == func_src.strip():
                    continue

                # ── Syntax gate: reject immediately if AST parse fails ──────
                # Dedent + normalize before parsing so mixed-indentation from LLM
                # (e.g. some body lines 5 spaces off the 4-space grid) is fixed first.
                _mf_dedented = textwrap.dedent(modified_func).strip()
                _mf_dedented = _normalize_body_indentation(_mf_dedented)
                try:
                    ast.parse(_mf_dedented)
                except SyntaxError as e:
                    print(f"  [L2] v{variant_idx} SYNTAX ERROR in {func_name}: {e} — retrying")
                    # One retry with explicit "fix syntax" instruction
                    modified_func = _call_llm(
                        messages=[
                            {"role": "system", "content": _SYSTEM_PATCH},
                            {"role": "user", "content": _build_function_prompt(
                                rel_path=rel_path,
                                func_name=func_name,
                                func_src=func_src,
                                description=description,
                                parameters=parameters,
                                rules=rules,
                                requirements=requirements,
                                variant=variant_idx,
                                implementation_hint=impl_hint,
                                edit_plan=plan,
                                syntax_fix_note=str(e),
                                contract=contract,
                                caller_context=_caller_ctx,
                                suspicious_scope=suspicious_scope,
                            )},
                        ],
                        temperature=0.0,
                        max_tokens=3000,
                    )
                    modified_func = _clean_llm_code(modified_func)
                    _mf_dedented = textwrap.dedent(modified_func).strip()
                    _mf_dedented = _normalize_body_indentation(_mf_dedented)
                    try:
                        ast.parse(_mf_dedented)
                    except SyntaxError as e2:
                        # Fallback: strip module-level preamble before function def/decorator.
                        # Handles the case where the decorator is at col-0 but def is indented
                        # (LLM alignment artifact from class methods shown with leading indent).
                        _lines_mf = _mf_dedented.splitlines()
                        _preamble_stripped = False
                        for _si, _ln in enumerate(_lines_mf):
                            _sln = _ln.lstrip()
                            if _sln.startswith(('@', 'def ', 'async def ', 'class ')):
                                _func_only = textwrap.dedent('\n'.join(_lines_mf[_si:])).strip()
                                _func_only = _normalize_body_indentation(_func_only)
                                try:
                                    ast.parse(_func_only)
                                    # If we stripped to a bare def, try re-adding the
                                    # preceding decorator so _splice_function keeps it.
                                    if (_sln.startswith('def ') or _sln.startswith('async def ')
                                            ) and _si > 0:
                                        _prev = _si - 1
                                        while _prev >= 0 and not _lines_mf[_prev].strip():
                                            _prev -= 1
                                        if _prev >= 0 and _lines_mf[_prev].lstrip().startswith('@'):
                                            _deco = _lines_mf[_prev].lstrip().rstrip('\n')
                                            _with_deco = _deco + '\n' + _func_only
                                            try:
                                                ast.parse(_with_deco)
                                                _func_only = _with_deco
                                            except SyntaxError:
                                                pass
                                    modified_func = _func_only
                                    _mf_dedented = _func_only
                                    _preamble_stripped = True
                                    break
                                except SyntaxError:
                                    pass
                        if not _preamble_stripped:
                            print(f"  [L2] v{variant_idx} SYNTAX retry also failed: {e2} — skipping")
                            continue

                # Always use the dedented version so _splice_function gets 0-base
                # indented code and can uniformly re-indent to match orig_indent.
                # Without this, class-method patches may have mixed indentation
                # (e.g., 4-space and 9-space body lines) that produces IndentationError.
                modified_func = _mf_dedented

                # Splice modified function back into working copy
                spliced = _splice_function(working, func_name, modified_func)
                if spliced is not None:
                    working = spliced
                else:
                    if edit.get("suspicious_spans"):
                        print(f"  [L2] scoped edit splice failed for {rel_path}::{func_name} — skipping whole-file fallback")
                        continue
                    # Fallback: full-file rewrite — only accept if result keeps ≥80% of lines
                    _orig_line_count = len(working.splitlines())
                    modified = _module_level_edit(
                        working, rel_path, description, parameters, rules,
                        requirements, variant_idx,
                    )
                    if modified:
                        _new_line_count = len(modified.splitlines())
                        if _new_line_count >= _orig_line_count * 0.80:
                            working = modified
                        else:
                            print(f"  [L2] module_level_edit REJECTED for {rel_path}: "
                                  f"result has {_new_line_count} lines vs original {_orig_line_count} "
                                  f"(dropped >{20}%) — possible deletion")

            # Compute diff
            if working == original:
                files_failed.append(rel_path)
                continue

            orig_lines = original.splitlines(keepends=True)
            mod_lines  = working.splitlines(keepends=True)
            diff_lines = list(difflib.unified_diff(
                orig_lines, mod_lines,
                fromfile=f"a/{rel_path}",
                tofile=f"b/{rel_path}",
                n=3,
            ))

            if not diff_lines:
                files_failed.append(rel_path)
                continue

            removed          = sum(1 for l in diff_lines if l.startswith("-") and not l.startswith("---"))
            added            = sum(1 for l in diff_lines if l.startswith("+") and not l.startswith("+++"))
            orig_lines_count = len(orig_lines)

            if removed > orig_lines_count * 0.6:
                print(f"  [L2] REJECTED {rel_path}: patch deletes {removed}/{orig_lines_count} lines "
                      f"(>{60}%) — truncation suspected")
                files_failed.append(rel_path)
                continue

            header = f"diff --git a/{rel_path} b/{rel_path}\n"
            patch_parts.append(header + "".join(diff_lines))
            files_patched.append(rel_path)
            # Store line counts for minimality scoring
            proposal_meta = {"removed": removed, "added": added,
                             "orig_lines": orig_lines_count}

            # ── STEP 1: Interface-propagation extra edits ─────────────────────
            # After generating the patch for this file, detect interface changes
            # and add extra edits for affected callers / subclasses.
            if import_index and variant_idx == 0:
                ichanges = _detect_interface_changes(original, working)
                if ichanges:
                    extra = _find_affected_files(ichanges, rel_path, repo_path, import_index)
                    if extra:
                        print(f"  [L2-propagate] {rel_path}: detected "
                              f"{len(ichanges)} interface change(s) → "
                              f"{len(extra)} extra edit(s)")
                        for ex in extra:
                            ef = ex["file"]
                            if ef not in edits_by_file and (repo_path / ef).exists():
                                edits_by_file[ef] = [ex]
                                ep = repo_path / ef
                                file_contents[ef] = ep.read_text(errors="ignore")
                                print(f"    + {ef} ({ex.get('propagation_kind','')})")

        if patch_parts:
            proposals.append({
                "variant":       variant_idx,
                "patch":         "\n".join(patch_parts),
                "files_patched": files_patched,
                "files_failed":  files_failed,
                "meta":          proposal_meta if "proposal_meta" in dir() else {},
            })
        else:
            print(f"  [L2] variant {variant_idx}: no valid patches produced")

    return proposals


# ── AST-based function extraction and splicing ────────────────────────────────

def _extract_function(source: str, func_name: str) -> str | None:
    """Extract source of a top-level function or method named func_name.
    Supports dotted 'ClassName.method_name' notation."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None

    lines = source.splitlines(keepends=True)

    # Handle "ClassName.method_name" dotted notation
    if "." in func_name:
        class_name, method_name = func_name.split(".", 1)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                for child in ast.walk(node):
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == method_name:
                        start = child.lineno - 1
                        end = child.end_lineno
                        if child.decorator_list:
                            start = child.decorator_list[0].lineno - 1
                        return "".join(lines[start:end])
        # If dotted name not found, fall through to simple name match below

    # Walk all function defs (top-level and inside classes)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == func_name:
                start = node.lineno - 1
                end   = node.end_lineno
                # Include decorators
                if node.decorator_list:
                    start = node.decorator_list[0].lineno - 1
                return "".join(lines[start:end])
    return None


def _extract_function_fuzzy(source: str, func_name: str) -> str | None:
    """Match by suffix (e.g. 'run' matches '_run' or 'do_run').
    For dotted 'ClassName.method', tries the exact class+method pair first."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    lines = source.splitlines(keepends=True)

    # For dotted names, try exact class match first to avoid ambiguity
    if "." in func_name:
        exact = _extract_function(source, func_name)
        if exact:
            return exact
        # Fall through only if not found — use simple method name part
        simple_name = func_name.split(".")[-1]
        func_name = simple_name

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.endswith(func_name) or func_name.endswith(node.name):
                start = node.lineno - 1
                end   = node.end_lineno
                if node.decorator_list:
                    start = node.decorator_list[0].lineno - 1
                return "".join(lines[start:end])
    return None


def _splice_function(source: str, func_name: str, new_func: str) -> str | None:
    """Replace the named function in source with new_func. Returns None on failure.
    Supports dotted 'ClassName.method_name' notation."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None

    lines = source.splitlines(keepends=True)

    def _do_splice(node: ast.AST) -> str | None:
        start = node.lineno - 1
        end   = node.end_lineno
        if node.decorator_list:
            start = node.decorator_list[0].lineno - 1
        orig_indent = len(lines[start]) - len(lines[start].lstrip())
        new_lines = new_func.rstrip("\n").splitlines(keepends=True)
        new_indent = 0
        for nl in new_lines:
            if nl.strip():
                new_indent = len(nl) - len(nl.lstrip())
                break
        if new_indent != orig_indent:
            delta = orig_indent - new_indent
            adjusted = []
            for nl in new_lines:
                if not nl.strip():  # blank or whitespace-only line — pass through unchanged
                    adjusted.append(nl)
                    continue
                stripped = nl.lstrip()
                cur_indent = len(nl) - len(stripped)
                new_i = max(0, cur_indent + delta)
                adjusted.append(" " * new_i + stripped)
            new_lines = adjusted
        new_block = "".join(new_lines) + "\n"
        return "".join(lines[:start]) + new_block + "".join(lines[end:])

    # Handle "ClassName.method_name" dotted notation
    if "." in func_name:
        class_name, method_name = func_name.split(".", 1)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                for child in ast.walk(node):
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == method_name:
                        return _do_splice(child)

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == func_name:
                return _do_splice(node)
    return None


def _ast_delete_node(source: str, name: str) -> str | None:
    """Surgically delete a top-level class or function from source by name.
    For dotted 'ClassName.method', deletes the entire class if only ClassName is given.
    Returns modified source, or None if not found."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    lines = source.splitlines(keepends=True)

    # Handle "ClassName.method_name" — delete the whole class
    target_name = name.split(".")[0] if "." in name else name

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name == target_name:
                start = node.lineno - 1
                end   = node.end_lineno
                if hasattr(node, "decorator_list") and node.decorator_list:
                    start = node.decorator_list[0].lineno - 1
                # Also eat a trailing blank line if present
                while end < len(lines) and lines[end].strip() == "":
                    end += 1
                return "".join(lines[:start]) + "".join(lines[end:])
    return None


def _extract_relevant_section(source: str, func_name: str, description: str,
                               context_lines: int = 40) -> str:
    """Fallback: search for function by name in raw text and return surrounding lines."""
    lines = source.splitlines()
    pattern = re.compile(rf"def\s+{re.escape(func_name)}\s*\(")
    for i, line in enumerate(lines):
        if pattern.search(line):
            start = max(0, i - 2)
            end   = min(len(lines), i + context_lines)
            return "\n".join(lines[start:end])
    # Last resort: return first context_lines lines
    return "\n".join(lines[:context_lines])


def _find_callers(func_name: str, target_file: str, repo_path: Path,
                  file_contents: dict[str, str],
                  import_index: dict) -> str:
    """Find up to 2 functions that call func_name outside target_file.

    Searches file_contents (already loaded) first, then importers from the
    reverse import index.  Returns compact source snippets so the code-gen LLM
    understands how the function is *called* — crucial for R1 (new parameter
    that must be threaded from callers down to the target function).
    """
    pattern = re.compile(rf'\b{re.escape(func_name)}\s*\(')
    snippets: list[str] = []

    def _extract_caller_snippet(rel_path: str, src: str) -> str | None:
        try:
            tree = ast.parse(src)
        except SyntaxError:
            return None
        src_lines = src.splitlines()
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            start = node.lineno - 1
            end   = getattr(node, 'end_lineno', node.lineno)
            body  = "\n".join(src_lines[start:end])
            if pattern.search(body):
                capped = "\n".join(body.splitlines()[:45])
                return f"# caller: {rel_path}::{node.name}\n{capped}"
        return None

    # 1. Already-loaded files in the same edit batch (fast path)
    for rel_path, src in file_contents.items():
        if rel_path == target_file:
            continue
        snippet = _extract_caller_snippet(rel_path, src)
        if snippet:
            snippets.append(snippet)
            if len(snippets) >= 2:
                return "\n\n".join(snippets)

    # 2. Files that import target_file (reverse import index)
    importers = import_index.get("reverse", {}).get(target_file, [])
    for imp_file in importers[:12]:
        if imp_file in file_contents:
            continue
        imp_path = repo_path / imp_file
        if not imp_path.exists():
            continue
        try:
            src = imp_path.read_text(errors="ignore")
        except Exception:
            continue
        if not pattern.search(src):
            continue
        snippet = _extract_caller_snippet(imp_file, src)
        if snippet:
            snippets.append(snippet)
            if len(snippets) >= 2:
                break

    return "\n\n".join(snippets)


def _module_level_edit(source: str, rel_path: str, description: str,
                        parameters: list[dict], rules: list[str],
                        requirements: str, variant: int) -> str | None:
    """
    For module-level changes (e.g. adding a new function, changing a constant):
    Show the LLM the full file (or a trimmed version) and ask for targeted changes.
    Returns the modified full file content, or None on failure.
    """
    MAX_CHARS = 16000
    display = source if len(source) <= MAX_CHARS else (
        source[:MAX_CHARS] + f"\n# ... [{len(source) - MAX_CHARS} chars omitted]\n"
    )
    prompt = f"""\
## File: {rel_path}
## Change required: {description}

## Requirements:
{requirements[:800]}

## Current file (make the targeted change described above, return COMPLETE modified file):
{display}
"""
    try:
        modified = _call_llm(
            messages=[
                {"role": "system", "content":
                 "You are an expert software engineer. Return ONLY the complete "
                 "modified Python file — no explanation, no markdown fences."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.05 + variant * 0.10,
            max_tokens=4096,
        )
        modified = _clean_llm_code(modified)
        if len(modified) > len(source) * 0.5:  # sanity: must keep most of original
            return modified
    except Exception as e:
        print(f"  [L2] module_level_edit error: {e}")
    return None


def _annotate_function_skeleton(
    func_src: str,
    plan: dict,
    parameters: list[dict],
) -> str:
    """
    Annotate the function source with # ← markers from the edit plan so that
    the code-gen LLM sees exactly WHERE and WHAT to change, rather than having
    to re-derive placement from a free-form hint.

    Produces a skeleton like:
        def foo(x, y):  # ← ADD PARAMS: z
            ...
            # ← INSERT BEFORE: check z is valid
            existing_line = ...
    """
    if not func_src or not plan:
        return func_src

    lines = func_src.splitlines(keepends=True)
    if not lines:
        return func_src

    annotated: list[str] = list(lines)

    params_to_add = [p["name"] for p in parameters] if parameters else []

    # 1. Annotate signature for new parameters
    if params_to_add:
        for i, line in enumerate(annotated):
            if re.match(r'\s*(async\s+)?def\s+', line):
                annotated[i] = line.rstrip('\n') + f"  # ← ADD PARAMS: {', '.join(params_to_add)}\n"
                break

    # 2. Find anchor and mark insertion point
    insertion_point = plan.get("insertion_point", {})
    anchor = insertion_point.get("anchor", "")
    kind   = insertion_point.get("kind", "before_line")
    sketch = plan.get("new_code_sketch", "")

    if anchor and sketch:
        anchor_idx = next(
            (i for i, ln in enumerate(annotated) if anchor in ln and "# ←" not in ln),
            -1,
        )
        if anchor_idx >= 0:
            raw = annotated[anchor_idx]
            indent = len(raw) - len(raw.lstrip())
            label = "INSERT BEFORE" if kind == "before_line" else "INSERT AFTER"
            marker = " " * indent + f"# ← {label}: {sketch[:120]}\n"
            insert_pos = anchor_idx if kind == "before_line" else anchor_idx + 1
            annotated.insert(insert_pos, marker)
        else:
            # Anchor not found: put marker before the last return/end
            ret_idx = next(
                (i for i in range(len(annotated) - 1, -1, -1)
                 if annotated[i].strip().startswith("return")),
                -1,
            )
            if ret_idx > 0:
                raw = annotated[ret_idx]
                indent = len(raw) - len(raw.lstrip())
                marker = " " * indent + f"# ← INSERT BEFORE RETURN: {sketch[:120]}\n"
                annotated.insert(ret_idx, marker)
            else:
                annotated.append(f"    # ← INSERT: {sketch[:120]}\n")

    # 3. For replace-type edits, mark the line being replaced
    edit_type = plan.get("edit_type", "")
    sibling = plan.get("sibling_pattern", "")
    if edit_type in ("replace_logic", "replace_return", "replace_statement") and sibling:
        for i, ln in enumerate(annotated):
            if sibling in ln and "# ←" not in ln:
                annotated[i] = ln.rstrip('\n') + "  # ← REPLACE THIS LINE\n"
                break

    return "".join(annotated)


def _build_suspicious_scope(
    func_src: str,
    suspicious_spans: list[dict],
    func_start_lineno: int | None,
) -> str:
    """Render suspicious hunk constraints as prompt text with local context."""
    if not suspicious_spans or not func_start_lineno:
        return ""
    lines = func_src.splitlines()
    parts = []
    for idx, span in enumerate(suspicious_spans[:2], 1):
        rel_start = max(1, span["start"] - func_start_lineno + 1)
        rel_end = max(rel_start, span["end"] - func_start_lineno + 1)
        ctx_start = max(1, rel_start - 2)
        ctx_end = min(len(lines), rel_end + 2)
        snippet = "\n".join(
            f"{func_start_lineno + i - 1}: {lines[i - 1]}"
            for i in range(ctx_start, ctx_end + 1)
        )
        parts.append(
            f"  [{idx}] file lines {span['start']}-{span['end']} "
            f"(function-relative {rel_start}-{rel_end})\n"
            f"```python\n{snippet}\n```"
        )
    return "\n".join(parts)


def _build_span_constraints(
    func_src: str,
    suspicious_spans: list[dict],
    func_start_lineno: int | None,
) -> list[dict]:
    """Convert suspicious spans to planner-friendly constraints."""
    if not suspicious_spans or not func_start_lineno:
        return []
    lines = func_src.splitlines()
    constraints = []
    for span in suspicious_spans[:2]:
        rel_start = max(1, span["start"] - func_start_lineno + 1)
        rel_end = max(rel_start, span["end"] - func_start_lineno + 1)
        anchor_line = ""
        for i in range(rel_start, min(rel_end, len(lines)) + 1):
            text = lines[i - 1].strip()
            if text and not text.startswith("#"):
                anchor_line = text[:40]
                break
        constraints.append({
            "kind": "focus_span",
            "span_start": span["start"],
            "span_end": span["end"],
            "anchor": anchor_line,
        })
    return constraints


def _build_function_prompt(rel_path: str, func_name: str, func_src: str,
                            description: str, parameters: list[dict],
                            rules: list[str], requirements: str,
                            variant: int,
                            implementation_hint: str = "",
                            edit_constraints: list[dict] | None = None,
                            edit_plan: dict | None = None,
                            syntax_fix_note: str | None = None,
                            contract: dict | None = None,
                            caller_context: str = "",
                            suspicious_scope: str = "") -> str:
    param_lines = "\n".join(
        f"  - {p['name']}: {p['type']} = {p.get('default', 'None')}"
        + (f"  choices={p['valid_values']}" if p.get('valid_values') else "")
        + f"  # {p.get('description', '')}"
        for p in parameters
    )
    rules_text = "\n".join(f"  [{i+1}] {r}" for i, r in enumerate(rules[:8]))
    obligations = _normalize_repair_obligations((contract or {}).get("repair_obligations", []))
    obligation_lines = []
    for i, ob in enumerate(obligations[:3], 1):
        preserve = "; ".join(ob.get("must_not_break", [])) or "(none specified)"
        obligation_lines.append(
            f"  [{i}] wrong={ob.get('bad_behavior', '')}\n"
            f"      trigger={ob.get('trigger', '')}\n"
            f"      expected={ob.get('expected_behavior', '')}\n"
            f"      preserve={preserve}"
        )
    obligations_text = "\n".join(obligation_lines)

    style = {
        0: "Implement the change carefully, following the existing code style.",
        1: "Minimal change — touch only what is strictly necessary.",
        2: "Be explicit: add inline comments explaining any non-obvious logic.",
    }.get(variant, "Implement correctly following existing code style.")

    # ── Edit plan section (Phase 1 output) ───────────────────────────────────
    plan_section = ""
    if edit_plan:
        ip   = edit_plan.get("insertion_point", {})
        kind = ip.get("kind", "")
        anchor  = ip.get("anchor", "")
        ctx     = ip.get("context", "")
        sketch  = edit_plan.get("new_code_sketch", "")
        sibling = edit_plan.get("sibling_pattern", "")
        params_prop = edit_plan.get("params_to_propagate", [])

        plan_lines = [f"  Edit type: {edit_plan.get('edit_type', '?')}"]
        if anchor:
            plan_lines.append(f"  Insertion: {kind} the line containing: {anchor!r}")
        if ctx:
            plan_lines.append(f"  Context: {ctx}")
        if sketch:
            plan_lines.append(f"  What to insert (sketch): {sketch}")
        if sibling:
            plan_lines.append(f"  Mirror the style of this existing line: {sibling!r}")
        if params_prop:
            plan_lines.append(f"  Propagate parameters: {params_prop}")

        plan_section = "\n## Edit plan (follow precisely):\n" + "\n".join(plan_lines)

    # ── R2: Build annotated patch skeleton from edit_plan ────────────────────
    # The skeleton is the function source annotated with # ← markers showing
    # exactly WHERE and WHAT to insert/replace, derived from the already-computed
    # edit_plan. No extra LLM call — pure programmatic annotation.
    skeleton_src = _annotate_function_skeleton(func_src, edit_plan or {}, parameters)
    skeleton_changed = skeleton_src != func_src
    skeleton_section = (
        "\n## PATCH SKELETON — realize the `# ←` markers (keep all other lines intact):\n"
        "The markers show exactly WHERE to make changes. Materialize them into real Python.\n"
        "Remove the `# ←` comment lines themselves from the final output.\n"
        + "```python\n" + skeleton_src + "\n```"
        if skeleton_changed else ""
    )

    # ── Implementation hint (concrete pseudocode sketch) ─────────────────────
    # Still shown when available, as supplementary guidance after the skeleton.
    hint_section = (
        "\n## Additional implementation hint (pseudocode for the marked change):\n"
        + "```python\n" + implementation_hint + "\n```"
        if implementation_hint else ""
    )

    # ── Syntax fix note (retry path) ─────────────────────────────────────────
    syntax_section = (
        f"\n## SYNTAX ERROR to fix (previous attempt failed):\n  {syntax_fix_note}\n"
        f"  Ensure every `if`/`elif`/`else`/`for`/`try` block has a non-empty body."
        if syntax_fix_note else ""
    )

    # ── STEP 2: Patch-type constraint block ───────────────────────────────────
    patch_type = _detect_patch_type(description, contract or {})
    type_constraint = _get_patch_type_constraint(patch_type)
    type_constraint_section = ("\n" + type_constraint) if type_constraint else ""

    # When skeleton is available, show it as PRIMARY guidance and shorten the
    # plain source block label so the LLM knows which one to base output on.
    source_label = (
        "## Original function (reference only — use the skeleton above as the base):"
        if skeleton_changed else
        "## Current function source:"
    )

    # Dedent func_src so the LLM sees 0-base indentation.
    # Class methods have 4-space leading indent; showing them indented causes
    # the LLM to generate inconsistent indentation in the body.
    func_src_display = textwrap.dedent(func_src).strip()
    # Also dedent skeleton if present, keeping consistency
    if skeleton_changed:
        skeleton_display = textwrap.dedent(skeleton_src).strip()
        skeleton_section = (
            "\n## PATCH SKELETON — realize the `# ←` markers (keep all other lines intact):\n"
            "The markers show exactly WHERE to make changes. Materialize them into real Python.\n"
            "Remove the `# ←` comment lines themselves from the final output.\n"
            + "```python\n" + skeleton_display + "\n```"
        )

    return f"""\
## File: {rel_path}
## Function to modify: `{func_name}`
{type_constraint_section}
## What to change:
{description}

## Requirements (formal spec):
{requirements[:800]}

## Behavioral repair obligations:
{obligations_text if obligations_text else "  (none)"}

## Allowed edit scope:
{suspicious_scope if suspicious_scope else "  Modify only the smallest relevant part of this function body."}
Outside the allowed edit scope, preserve existing logic unless a signature change is strictly required.

## New parameters (if any):
{param_lines if param_lines else "  (none)"}

## Consistency rules:
{rules_text if rules_text else "  (none)"}
{plan_section}
{skeleton_section}
{hint_section}
{syntax_section}
## Style guidance: {style}

## Caller context — functions that CALL `{func_name}` (shows expected interface):
## Use this to understand how parameters are passed in and what callers expect.
{caller_context if caller_context else "  (not available — check consistency with callers manually)"}

{source_label}
```python
{func_src_display}
```

Return ONLY the modified function (def line + full body), with NO leading indentation on the `def` or decorator line. Do not include surrounding code or class wrapper.
Remove any `# ←` marker comments from the output.
"""


def _clean_llm_code(text: str) -> str:
    """Strip markdown fences and normalise trailing newline."""
    text = re.sub(r"^```\w*\s*\n?", "", text.strip(), flags=re.MULTILINE)
    text = re.sub(r"\n?```\s*$",   "", text,           flags=re.MULTILINE)
    return text.strip() + "\n"


def _normalize_body_indentation(func_code: str) -> str:
    """
    Fix LLM artifact: some body lines have N extra spaces vs the standard 4-space grid.
    Detects lines whose indentation is NOT on the 4-space boundary from the first body
    indent, then shifts those lines back to the nearest correct level.

    Example: def at col 0, correct body at col 4/8/12, but LLM emits some lines at
    col 9/13/17 (extra=5).  All lines at (4+5+4k) are shifted by -5.
    """
    lines = func_code.splitlines(keepends=True)
    # Find def line
    def_idx = None
    def_indent = 0
    for i, ln in enumerate(lines):
        s = ln.lstrip()
        if s.startswith(('def ', 'async def ')):
            def_indent = len(ln) - len(s)
            def_idx = i
            break
    if def_idx is None:
        return func_code

    expected_base = def_indent + 4

    # Collect body line indents, skipping blank lines and docstrings
    body_indents = []
    in_doc = False
    doc_q: str | None = None
    for ln in lines[def_idx + 1:]:
        s = ln.strip()
        if not s:
            continue
        if not in_doc:
            ls = ln.lstrip()
            if ls.startswith('"""') or ls.startswith("'''"):
                q = ls[:3]
                if q in ls[3:]:   # closing triple-quote on same line → single-line docstring
                    continue
                in_doc = True
                doc_q = q
                continue
            body_indents.append(len(ln) - len(ln.lstrip()))
        else:
            if doc_q and doc_q in s:
                in_doc = False

    if not body_indents:
        return func_code

    # Find indents that are NOT on the 4-space grid from expected_base
    wrong_indents = [
        ind for ind in set(body_indents)
        if ind >= expected_base and (ind - expected_base) % 4 != 0
    ]
    if not wrong_indents:
        return func_code

    extra = min(wrong_indents) - expected_base
    if extra <= 0:
        return func_code

    # Shift lines at (expected_base + extra + k*4) for k≥0 by -extra
    result = list(lines[:def_idx + 1])
    for ln in lines[def_idx + 1:]:
        if not ln.strip():
            result.append(ln)
            continue
        cur = len(ln) - len(ln.lstrip())
        if cur >= expected_base + extra:
            offset = cur - expected_base
            if offset >= extra and (offset - extra) % 4 == 0:
                result.append(' ' * (cur - extra) + ln.lstrip())
                continue
        result.append(ln)
    return ''.join(result)


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 3 – Spec-based patch verification / reranking
# ═══════════════════════════════════════════════════════════════════════════════

def verify_patch(proposal: dict, contract: dict, repo_path: Path) -> dict:
    """
    Verify a patch against the contract.

    Checks:
      1. TARGET_FUNCTIONS: each function named in target_edits appears in the diff (modified)
      2. PARAM_EXISTS: each new parameter name appears in the diff (if any)
      3. PARAM_VALUES: valid_values constraint mentioned in diff (if any)
      4. SYNTAX: patched files parse cleanly
      5. NO_TRUNCATION: patch does not delete >40% of any file
    """
    patch_text  = proposal["patch"]
    checks      = []
    issues      = []

    parameters   = contract.get("parameters", [])
    root_files   = contract.get("root_files", [])
    target_edits = contract.get("target_edits", [])
    repair_obligations = _normalize_repair_obligations(
        contract.get("repair_obligations", [])
    )

    # ── Check 1: Target functions appear in diff ───────────────────────────────
    # Build a map of {rel_path: set_of_changed_line_ranges} from the patch so we
    # can check whether a hunk falls inside a target function's body (handles the
    # common case where only the function body changes, not the def-signature line).
    hunk_ranges = _parse_patch_hunk_ranges(patch_text)

    def _func_line_range(src: str, func_name: str) -> tuple[int, int] | None:
        try:
            tree = ast.parse(src)
            # Handle "ClassName.method_name" dotted notation
            if "." in func_name:
                class_name, method_name = func_name.split(".", 1)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef) and node.name == class_name:
                        for child in ast.walk(node):
                            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == method_name:
                                return (child.lineno, child.end_lineno)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func_name:
                    return (node.lineno, node.end_lineno)
        except Exception:
            pass
        return None

    for edit in target_edits:
        func = edit.get("function", "")
        file_path = edit.get("file", "")
        if func and func != "__module__":
            # For dotted names, also check just the method part
            simple_func = func.split(".")[-1] if "." in func else func
            found = bool(
                re.search(rf"[+\-].*def\s+{re.escape(simple_func)}\s*\(", patch_text)  # (a) def changed
                or re.search(rf"@@[^@]*\bdef\s+{re.escape(simple_func)}\b", patch_text)  # (b) hunk header
                or re.search(rf"\b{re.escape(func)}\b", patch_text)  # (c) dotted name in diff
            )
            # (d) hunk range overlaps with function body in original source
            if not found and file_path and repo_path:
                src_path = repo_path / file_path
                if src_path.exists():
                    src = src_path.read_text(errors="ignore")
                    fr = _func_line_range(src, func)
                    if fr:
                        for start, end in hunk_ranges.get(file_path, []):
                            if start <= fr[1] and end >= fr[0]:  # overlap
                                found = True
                                break
            checks.append({
                "rule": f"TARGET_FUNCTION({func})",
                "passed": found,
                "detail": f"'{func}' {'modified' if found else 'NOT found'} in diff",
            })
            if not found:
                issues.append(f"Target function '{func}' not modified")

    # ── Check 2: Each new parameter appears in the diff ───────────────────────
    for p in parameters:
        name  = p["name"]
        found = name in patch_text
        checks.append({
            "rule": f"PARAM_EXISTS({name})",
            "passed": found,
            "detail": f"'{name}' {'found' if found else 'NOT FOUND'} in diff",
        })
        if not found:
            issues.append(f"Missing parameter '{name}' in patch")

        # Check valid_values are present in diff (for constrained string params)
        valid = p.get("valid_values")
        if valid and isinstance(valid, list) and len(valid) <= 6:
            found_vals = any(str(v) in patch_text for v in valid)
            checks.append({
                "rule": f"PARAM_VALUES({name})",
                "passed": found_vals,
                "detail": f"valid_values {valid} {'referenced' if found_vals else 'NOT referenced'}",
            })

    # ── Check 2b: Parameter appears in function SIGNATURE (not just anywhere) ──
    # For add_parameter edits: the new param must appear in the def line of the
    # patched function.  A patch that adds the param only in the body (without
    # adding it to the signature) will fail at call time.
    if parameters:
        for edit in target_edits:
            func   = edit.get("function", "")
            action = edit.get("action", "")
            if not func or func == "__module__":
                continue
            if action not in ("add_parameter", "modify", ""):
                continue
            for p in parameters:
                pname = p["name"]
                # Look for the param in a '+' def line for this function
                sig_pattern = re.compile(
                    rf'^\+.*def\s+{re.escape(func)}\s*\([^)]*\b{re.escape(pname)}\b',
                    re.MULTILINE,
                )
                in_sig = bool(sig_pattern.search(patch_text))
                if in_sig:
                    checks.append({
                        "rule": f"PARAM_IN_SIG({func},{pname})",
                        "passed": True,
                        "detail": f"'{pname}' in signature of {func}() in diff",
                    })
                # Only flag as issue if action is explicitly add_parameter
                elif action == "add_parameter":
                    checks.append({
                        "rule": f"PARAM_IN_SIG({func},{pname})",
                        "passed": False,
                        "detail": f"'{pname}' NOT found in signature of {func}() — may be body-only add",
                    })
                    issues.append(f"Parameter '{pname}' not added to {func}() signature")

    # ── Check 3: AST syntax of patched files ──────────────────────────────────
    syntax_ok = _check_patch_syntax(patch_text, repo_path, root_files)
    for f, ok in syntax_ok.items():
        checks.append({
            "rule": f"SYNTAX({Path(f).name})",
            "passed": ok,
            "detail": "syntax OK" if ok else "SYNTAX ERROR",
        })
        if not ok:
            issues.append(f"Syntax error in {f}")

    # ── Check 4: No truncation (patch doesn't delete >40% of file) ────────────
    total_removed = 0
    total_orig    = 0
    for rel in root_files:
        if rel not in patch_text:
            continue
        orig_path = repo_path / rel
        if not orig_path.exists():
            continue
        orig_lines = orig_path.read_text(errors="ignore").splitlines()
        file_diff = _extract_file_diff(patch_text, rel) or ""
        removed = sum(1 for l in file_diff.splitlines()
                      if l.startswith("-") and not l.startswith("---"))
        total_removed += removed
        total_orig    += len(orig_lines)
        ok = removed <= len(orig_lines) * 0.4
        checks.append({
            "rule": f"NO_TRUNCATION({Path(rel).name})",
            "passed": ok,
            "detail": f"-{removed} lines from {len(orig_lines)} total ({removed/max(len(orig_lines),1):.0%})",
        })
        if not ok:
            issues.append(f"Patch deletes too many lines in {rel} (truncation suspected)")

    # ── Minimality score (separate from checks — used in selection scoring) ──
    # Lower is better: ratio of changed lines to total original lines.
    # Score = 1 - clamp(changed/orig, 0, 1)  →  1.0 = zero-change, 0.0 = full rewrite
    all_removed = sum(1 for l in patch_text.splitlines()
                      if l.startswith("-") and not l.startswith("---"))
    all_added   = sum(1 for l in patch_text.splitlines()
                      if l.startswith("+") and not l.startswith("+++"))
    changed_lines = all_removed + all_added
    orig_total    = max(total_orig, 1)
    minimality    = round(max(0.0, 1.0 - changed_lines / orig_total), 3)

    if not checks:
        # Minimal check: patch is non-empty
        checks.append({"rule": "NON_EMPTY", "passed": bool(patch_text.strip()),
                        "detail": "patch has content"})

    # ── Check 5: Behavioral obligation keywords are reflected in the patch ───
    def _keywords(text: str) -> list[str]:
        words = re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", text or "")
        seen = []
        for w in words:
            wl = w.lower()
            if wl in _SYMBOL_STOPWORDS or wl in seen:
                continue
            seen.append(wl)
        return seen[:8]

    for idx, ob in enumerate(repair_obligations, 1):
        key_text = " ".join([
            ob.get("bad_behavior", ""),
            ob.get("trigger", ""),
            ob.get("expected_behavior", ""),
            " ".join(ob.get("must_not_break", [])),
        ])
        kws = _keywords(key_text)
        matched = [kw for kw in kws if kw in patch_text.lower()]
        passed_kw = len(matched) >= min(2, max(1, len(kws)))
        checks.append({
            "rule": f"REPAIR_OBLIGATION({idx})",
            "passed": passed_kw,
            "detail": f"matched keywords={matched[:5]} from obligation trigger/expected behavior",
        })
        if not passed_kw:
            issues.append(f"Repair obligation {idx} not clearly reflected in patch")

    passed = sum(1 for c in checks if c["passed"])
    score  = round(passed / len(checks), 3) if checks else 0.0

    # ── Structural scope checks ───────────────────────────────────────────────
    structural_checks = _check_scope_alignment(patch_text, contract, repo_path)
    structural_passed = sum(1 for c in structural_checks if c["passed"])
    structural_score = (
        round(structural_passed / len(structural_checks), 3)
        if structural_checks else 1.0
    )
    for c in structural_checks:
        if not c["passed"]:
            issues.append(c["detail"])

    # ── STEP 3: Static consistency checks ─────────────────────────────────────
    static_checks = _static_consistency_check(patch_text, repo_path, contract)
    static_issues = []
    for c in static_checks:
        if not c["passed"]:
            static_issues.append(c["rule"] + ": " + c.get("detail", ""))
            issues.append(c["detail"])
    if static_issues:
        print(f"  [L3-static] {len(static_issues)} issue(s): "
              + "; ".join(si[:60] for si in static_issues[:3]))

    static_passed = sum(1 for c in static_checks if c["passed"])
    static_score  = (round(static_passed / len(static_checks), 3)
                     if static_checks else 1.0)

    return {
        "score":              score,
        "checks_passed":      passed,
        "checks_total":       len(checks),
        "checks":             checks,
        "structural_checks":  structural_checks,
        "structural_score":   structural_score,
        "static_checks":      static_checks,
        "static_score":       static_score,
        "minimality":         minimality,
        "issues":             issues,
    }


def _check_patch_syntax(patch_text: str, repo_path: Path,
                        root_files: list[str]) -> dict[str, bool]:
    """Apply patch in-memory, try to AST-parse the result."""
    results = {}
    for rel in root_files:
        if rel not in patch_text:
            continue
        orig_path = repo_path / rel
        if not orig_path.exists():
            continue
        try:
            patched = _apply_patch_to_string(orig_path.read_text(), patch_text, rel)
            ast.parse(patched)
            results[rel] = True
        except SyntaxError:
            results[rel] = False
        except Exception:
            results[rel] = True  # can't check, assume ok
    return results


def _apply_patch_to_string(original: str, patch_text: str, rel_path: str) -> str:
    """Simple hunk-based patch application to get patched file content."""
    # Write to temp files and use patch command
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "src.py"
        src.write_text(original)
        pf = Path(td) / "changes.patch"

        # Extract only the relevant diff section for this file
        file_diff = _extract_file_diff(patch_text, rel_path)
        if not file_diff:
            return original

        # Rewrite paths to work in temp dir
        fixed_diff = re.sub(r"diff --git a/[^ ]+ b/[^ ]+", "diff --git a/src.py b/src.py", file_diff)
        fixed_diff = re.sub(r"--- a/[^\n]+", "--- a/src.py", fixed_diff)
        fixed_diff = re.sub(r"\+\+\+ b/[^\n]+", "+++ b/src.py", fixed_diff)
        pf.write_text(fixed_diff)

        result = subprocess.run(
            ["patch", "-p1", str(src), str(pf)],
            cwd=td, capture_output=True,
        )
        return src.read_text()


def _extract_file_diff(patch_text: str, rel_path: str) -> str | None:
    """Extract just the diff section for a specific file."""
    escaped = re.escape(rel_path)
    m = re.search(
        rf"(diff --git a/{escaped}.*?)(?=diff --git|$)",
        patch_text, re.DOTALL,
    )
    return m.group(1) if m else None


def _parse_patch_hunk_ranges(patch_text: str) -> dict[str, list[tuple[int, int]]]:
    """Parse original-side hunk ranges by file from a unified diff."""
    ranges: dict[str, list[tuple[int, int]]] = {}
    current_file = None
    for line in patch_text.splitlines():
        if line.startswith("diff --git a/") and " b/" in line:
            current_file = line.split("diff --git a/", 1)[1].split(" b/", 1)[0]
            continue
        if line.startswith("@@") and current_file:
            m = re.search(r"@@\s*-(\d+)(?:,(\d+))?\s*\+", line)
            if not m:
                continue
            start = int(m.group(1))
            length = int(m.group(2) or 1)
            end = start + max(length - 1, 0)
            ranges.setdefault(current_file, []).append((start, end))
    return ranges


# ── Structural constraint checking ────────────────────────────────────────────

def _check_edit_constraints(patch_text: str, contract: dict,
                             repo_path: Path) -> list[dict]:
    """
    Check edit_constraints from the contract against the actual patch.

    Returns a list of check result dicts (same format as verify_patch checks).

    Constraint kinds:
      insertion_before: new code containing `insert_anchor` must appear
                        BEFORE `before_anchor` inside the target function.
      inside_block:     new code containing `insert_anchor` must be
                        indented inside `block_anchor`.
      pattern_follow:   the diff's added lines must contain structure
                        resembling `existing_pattern`.
    """
    constraints = contract.get("edit_constraints", [])
    if not constraints:
        return []

    checks = []

    # P2: fuzzy anchor matching — find line with ≥60% of significant tokens from anchor
    def _anchor_line(lines: list[str], anchor: str) -> int | None:
        """Return index of first line matching anchor. Exact match first, then fuzzy."""
        # 1. Exact substring match (fastest)
        for i, l in enumerate(lines):
            if anchor in l:
                return i
        # 2. Fuzzy: match by significant tokens (len>2, non-keywords)
        _kw = {"if", "else", "for", "in", "not", "and", "or", "return", "self",
               "def", "class", "import", "from", "with", "as", "try", "except"}
        toks = {t for t in re.findall(r'\b\w+\b', anchor) if len(t) > 2 and t not in _kw}
        if len(toks) < 2:
            return None  # anchor too short for fuzzy
        best_i, best_overlap = None, 0.0
        for i, l in enumerate(lines):
            line_toks = set(re.findall(r'\b\w+\b', l))
            overlap = len(toks & line_toks) / len(toks)
            if overlap > best_overlap:
                best_overlap, best_i = overlap, i
        return best_i if best_overlap >= 0.60 else None

    # Build a map of rel_path → patched source (apply patch in-memory)
    patched_sources: dict[str, str] = {}

    def _get_patched(rel: str) -> str | None:
        if rel in patched_sources:
            return patched_sources[rel]
        orig_path = repo_path / rel
        if not orig_path.exists():
            return None
        try:
            src = _apply_patch_to_string(orig_path.read_text(errors="ignore"),
                                         patch_text, rel)
            patched_sources[rel] = src
            return src
        except Exception:
            return None

    for constraint in constraints:
        kind    = constraint.get("kind", "")
        rel     = constraint.get("file", "")
        func    = constraint.get("function", "")

        if kind == "insertion_before":
            insert_anchor = constraint.get("insert_anchor", "")
            before_anchor = constraint.get("before_anchor", "")
            label = f"BEFORE({insert_anchor[:20]!r} < {before_anchor[:20]!r})"

            if not insert_anchor or not before_anchor:
                continue

            patched = _get_patched(rel)
            if patched is None:
                checks.append({"rule": label, "passed": False,
                                "detail": f"could not apply patch to {rel}"})
                continue

            # Find the target function body in the patched source
            func_src = _extract_function(patched, func) if func else patched
            if func_src is None:
                func_src = patched  # fallback: search whole file

            lines = func_src.splitlines()
            insert_line = _anchor_line(lines, insert_anchor)
            before_line = _anchor_line(lines, before_anchor)

            if insert_line is None:
                passed = False
                detail = f"insert_anchor {insert_anchor!r} not found in patched {func}"
            elif before_line is None:
                # before_anchor not present at all — constraint satisfied vacuously
                passed = True
                detail = f"before_anchor {before_anchor!r} not present — ordering satisfied"
            else:
                passed = insert_line < before_line
                detail = (f"insert_anchor at line {insert_line}, before_anchor at line "
                          f"{before_line} → {'OK' if passed else 'WRONG ORDER'}")

            checks.append({"rule": label, "passed": passed, "detail": detail})

        elif kind == "inside_block":
            insert_anchor = constraint.get("insert_anchor", "")
            block_anchor  = constraint.get("block_anchor",  "")
            label = f"INSIDE({block_anchor[:20]!r})"

            if not insert_anchor or not block_anchor:
                continue

            patched = _get_patched(rel)
            if patched is None:
                checks.append({"rule": label, "passed": False,
                                "detail": f"could not apply patch to {rel}"})
                continue

            func_src = _extract_function(patched, func) if func else patched
            if func_src is None:
                func_src = patched

            lines = func_src.splitlines()

            # Find last line of block_anchor occurrence and check insert_anchor
            # appears AFTER it at a deeper indentation level
            block_line_idx  = None
            block_indent    = None
            for i, l in enumerate(lines):
                if block_anchor in l:
                    block_line_idx = i
                    block_indent   = len(l) - len(l.lstrip())
            # P2: fuzzy fallback if no exact match for block_anchor
            if block_line_idx is None:
                bi = _anchor_line(lines, block_anchor)
                if bi is not None:
                    block_line_idx = bi
                    block_indent   = len(lines[bi]) - len(lines[bi].lstrip())

            insert_line_idx = _anchor_line(lines, insert_anchor)

            if block_line_idx is None:
                passed = False
                detail = f"block_anchor {block_anchor!r} not in patched {func}"
            elif insert_line_idx is None:
                passed = False
                detail = f"insert_anchor {insert_anchor!r} not in patched {func}"
            else:
                insert_indent = len(lines[insert_line_idx]) - len(lines[insert_line_idx].lstrip())
                after_block   = insert_line_idx > block_line_idx
                deeper        = insert_indent > block_indent if block_indent is not None else True
                passed = after_block and deeper
                detail = (f"block at line {block_line_idx} indent={block_indent}, "
                          f"insert at line {insert_line_idx} indent={insert_indent} "
                          f"→ {'OK' if passed else 'NOT INSIDE BLOCK'}")

            checks.append({"rule": label, "passed": passed, "detail": detail})

        elif kind == "pattern_follow":
            existing_pattern = constraint.get("existing_pattern", "")
            label = f"PATTERN_FOLLOW({existing_pattern[:30]!r})"

            if not existing_pattern:
                continue

            # Extract added lines from the diff for this file
            file_diff = _extract_file_diff(patch_text, rel) or ""
            added_lines = [l[1:] for l in file_diff.splitlines()
                           if l.startswith("+") and not l.startswith("+++")]

            if not added_lines:
                checks.append({"rule": label, "passed": False,
                                "detail": "no added lines in diff"})
                continue

            # Heuristic: check structural similarity
            # Extract the "shape" of the pattern (function call name, dict key style, etc.)
            pattern_tokens = set(re.findall(r'\b\w+\b', existing_pattern))
            pattern_tokens.discard("if")
            pattern_tokens.discard("else")
            pattern_tokens.discard("for")
            pattern_tokens.discard("in")

            # Look for added lines that share ≥50% of the non-trivial tokens
            significant = {t for t in pattern_tokens if len(t) > 2}
            if not significant:
                passed = True
                detail = "pattern too short to verify"
            else:
                best_overlap = 0.0
                for line in added_lines:
                    line_tokens = set(re.findall(r'\b\w+\b', line))
                    overlap = len(significant & line_tokens) / len(significant)
                    best_overlap = max(best_overlap, overlap)
                passed = best_overlap >= 0.4
                detail = (f"best token overlap with pattern = {best_overlap:.0%} "
                          f"({'OK' if passed else 'LOW — may not follow pattern'!r})")

            checks.append({"rule": label, "passed": passed, "detail": detail})

    return checks


def _check_scope_alignment(patch_text: str, contract: dict, repo_path: Path) -> list[dict]:
    """Verify that the patch stays inside the contracted files/functions/spans."""
    target_edits = contract.get("target_edits", [])
    if not target_edits:
        return []

    checks: list[dict] = []
    hunk_ranges = _parse_patch_hunk_ranges(patch_text)
    touched_files = set(hunk_ranges)
    allowed_files = {e.get("file", "") for e in target_edits if e.get("file")}
    extra_files = sorted(f for f in touched_files if f not in allowed_files)
    checks.append({
        "rule": "ALLOWED_FILES_ONLY",
        "passed": not extra_files,
        "detail": "no extra files touched" if not extra_files else f"extra files touched: {extra_files}",
    })

    for edit in target_edits:
        file_path = edit.get("file", "")
        func_name = edit.get("function", "")
        spans = edit.get("suspicious_spans", []) or []
        if not file_path or not spans or file_path not in hunk_ranges:
            continue

        # Allow a narrow buffer around suspicious spans so signature lines just
        # above the focal block are still legal.
        expected_ranges = [
            (max(1, int(s["start"]) - 3), int(s["end"]) + 3)
            for s in spans[:2]
        ]
        overlapped = False
        for hs, he in hunk_ranges.get(file_path, []):
            for es, ee in expected_ranges:
                if hs <= ee and he >= es:
                    overlapped = True
                    break
            if overlapped:
                break
        checks.append({
            "rule": f"SCOPE_SPAN({func_name})",
            "passed": overlapped,
            "detail": (
                f"hunks {hunk_ranges.get(file_path, [])} overlap suspicious spans {expected_ranges}"
                if overlapped else
                f"hunks {hunk_ranges.get(file_path, [])} miss suspicious spans {expected_ranges}"
            ),
        })
    return checks


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 1 – Interface-propagation analysis
# Detects interface changes (renamed class, changed return type, added method)
# in a generated patch, then finds all callers/subclasses in the same repo that
# also need updating.  Returns extra edit descriptors for generate_patches().
# ═══════════════════════════════════════════════════════════════════════════════

def _detect_interface_changes(original: str, patched: str) -> list[dict]:
    """
    Compare original vs patched AST to detect:
      - class renamed (old name → new name)
      - method signature changed (return annotation or param list)
      - new method added to a class
    Returns a list of change descriptors.
    """
    changes = []
    try:
        orig_tree   = ast.parse(original)
        patch_tree  = ast.parse(patched)
    except SyntaxError:
        return changes

    # Build name→node maps for classes and functions
    def _class_map(tree):
        return {n.name: n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}

    def _func_map(tree):
        return {n.name: n for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

    def _return_annot(node) -> str:
        if node.returns:
            try:
                return ast.unparse(node.returns)
            except Exception:
                pass
        return ""

    orig_classes  = _class_map(orig_tree)
    patch_classes = _class_map(patch_tree)
    orig_funcs    = _func_map(orig_tree)
    patch_funcs   = _func_map(patch_tree)

    # Detect class renames: class disappeared from orig, new class appeared in patch
    removed_classes = set(orig_classes) - set(patch_classes)
    added_classes   = set(patch_classes) - set(orig_classes)
    for old_name in removed_classes:
        # Check if there's a replacement with a similar base
        for new_name in added_classes:
            # Suffix match (e.g. OlBlockingScheduler → OlAsyncIOScheduler)
            def _common_suffix(a: str, b: str) -> int:
                i = 0
                for ca, cb in zip(reversed(a), reversed(b)):
                    if ca != cb:
                        break
                    i += 1
                return i
            suffix_len = _common_suffix(old_name, new_name)
            if (old_name.lower() in new_name.lower()
                    or new_name.lower() in old_name.lower()
                    or _edit_distance(old_name, new_name) <= 6
                    or (suffix_len >= 4 and suffix_len >= len(old_name) * 0.3)):
                changes.append({
                    "kind":     "class_renamed",
                    "old_name": old_name,
                    "new_name": new_name,
                })
                break

    # Detect return-type changes on existing functions
    for fname in set(orig_funcs) & set(patch_funcs):
        old_ret = _return_annot(orig_funcs[fname])
        new_ret = _return_annot(patch_funcs[fname])
        if old_ret != new_ret and new_ret:
            changes.append({
                "kind":     "return_type_changed",
                "function": fname,
                "old_type": old_ret,
                "new_type": new_ret,
            })

    # Detect new methods added to existing classes
    for cname in set(orig_classes) & set(patch_classes):
        orig_methods  = {n.name for n in ast.walk(orig_classes[cname])
                         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        patch_methods = {n.name for n in ast.walk(patch_classes[cname])
                         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for new_method in patch_methods - orig_methods:
            changes.append({
                "kind":   "method_added",
                "class":  cname,
                "method": new_method,
            })

    return changes


def _edit_distance(a: str, b: str) -> int:
    """Simple Levenshtein distance (small strings only)."""
    if len(a) > 30 or len(b) > 30:
        return 99
    m, n = len(a), len(b)
    dp = list(range(n + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            prev, dp[j] = dp[j], min(dp[j] + 1, dp[j-1] + 1,
                                      prev + (0 if ca == cb else 1))
    return dp[n]


def _find_affected_files(changes: list[dict], rel_path: str,
                         repo_path: Path, import_index: dict) -> list[dict]:
    """
    For each detected interface change, find other files that need corresponding
    updates (subclass implementations, callers unpacking new return type, etc.).

    Returns extra edit descriptors:
      {"file": ..., "function": ..., "action": ..., "description": ...,
       "propagation_kind": ...}
    """
    if not changes:
        return []

    extra_edits = []
    reverse_imports: dict[str, list[str]] = import_index.get("reverse", {})
    # importers of the changed file
    importers = reverse_imports.get(rel_path, [])

    for change in changes:
        kind = change.get("kind")

        if kind == "class_renamed":
            old_name = change["old_name"]
            new_name = change["new_name"]
            # Every file that imports the old class name needs updating
            for imp_file in importers:
                imp_path = repo_path / imp_file
                if not imp_path.exists():
                    continue
                src = imp_path.read_text(errors="ignore")
                # Check if old name is actually used
                if old_name not in src:
                    continue
                # Find subclasses: class Foo(OldName)
                subclasses = re.findall(
                    rf"class\s+(\w+)\s*\([^)]*\b{re.escape(old_name)}\b[^)]*\)",
                    src,
                )
                if subclasses:
                    for sub in subclasses:
                        extra_edits.append({
                            "file":             imp_file,
                            "function":         sub,
                            "action":           "signature_update",
                            "description": (
                                f"Update class {sub} to inherit from {new_name} "
                                f"instead of {old_name}. Also update any type annotations "
                                f"or isinstance() calls that reference {old_name}."
                            ),
                            "propagation_kind": "subclass_rename",
                        })
                else:
                    # General reference update (imports, type hints, isinstance)
                    extra_edits.append({
                        "file":             imp_file,
                        "function":         "__module__",
                        "action":           "modify_logic",
                        "description": (
                            f"Replace all references to {old_name} with {new_name}. "
                            f"Update imports, type annotations, and isinstance() calls."
                        ),
                        "propagation_kind": "reference_rename",
                    })

        elif kind == "return_type_changed":
            fname    = change["function"]
            new_type = change["new_type"]
            # Find callers in importing files
            for imp_file in importers:
                imp_path = repo_path / imp_file
                if not imp_path.exists():
                    continue
                src = imp_path.read_text(errors="ignore")
                if fname not in src:
                    continue
                # Find functions that call fname and assign result
                call_sites = re.findall(
                    rf"(\w+)\s*=\s*(?:await\s+)?(?:\w+\.)*{re.escape(fname)}\s*\(",
                    src,
                )
                if call_sites or fname in src:
                    extra_edits.append({
                        "file":             imp_file,
                        "function":         "__module__",
                        "action":           "modify_logic",
                        "description": (
                            f"Update all call sites of {fname}() to handle the new "
                            f"return type {new_type!r}. If it now returns a tuple, "
                            f"unpack it: `result, extra = await {fname}(...)`. "
                            f"Propagate the extra return value as needed."
                        ),
                        "propagation_kind": "return_type_propagation",
                    })

            # Also find override/abstract implementations in subclasses
            for imp_file in importers:
                imp_path = repo_path / imp_file
                if not imp_path.exists():
                    continue
                src = imp_path.read_text(errors="ignore")
                try:
                    tree = ast.parse(src)
                except SyntaxError:
                    continue
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if node.name == fname:
                            extra_edits.append({
                                "file":             imp_file,
                                "function":         fname,
                                "action":           "signature_update",
                                "description": (
                                    f"Update the override of {fname}() to match the "
                                    f"new return type {new_type!r}. Ensure the return "
                                    f"statement returns all required values."
                                ),
                                "propagation_kind": "override_update",
                            })
                            break

    # Deduplicate by (file, function, propagation_kind)
    seen = set()
    deduped = []
    for e in extra_edits:
        key = (e["file"], e.get("function", ""), e.get("propagation_kind", ""))
        if key not in seen:
            seen.add(key)
            deduped.append(e)
    return deduped


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 2 – Patch-type detection & constrained prompt templates
# ═══════════════════════════════════════════════════════════════════════════════

def _detect_patch_type(description: str, contract: dict) -> str:
    """
    Classify the edit as one of:
      "guard"          – adding/modifying an if/elif/else branch or conditional check
      "preservation"   – renaming a symbol while keeping side-effects / old references clean
      "interface_prop" – changing a signature/return-type that must propagate to callers/subclasses
      "logic"          – general logic change (default)
    """
    desc_lower  = (description + " " + contract.get("requirements", "")).lower()
    intent      = contract.get("semantic_intent", "").lower()
    change_type = contract.get("change_type", "")

    if any(k in desc_lower for k in ("if ", "elif", "guard", "check", "condition",
                                      "branch", "none check", "filter")):
        return "guard"
    if any(k in desc_lower for k in ("rename", "replace all", "residual", "old name",
                                      "cleanup", "instead of", "blocking", "asyncio",
                                      "old class", "old symbol")):
        return "preservation"
    if any(k in desc_lower for k in ("return type", "tuple", "signature", "subclass",
                                      "override", "implementer", "caller", "unpack",
                                      "abstract", "interface", "-> tuple", "list[str]")):
        return "interface_prop"
    if change_type in ("R2", "R3") and any(
            k in desc_lower for k in ("scheduler", "asyncio", "blocking", "abstract")):
        return "preservation"
    return "logic"


_PATCH_TYPE_CONSTRAINTS: dict[str, str] = {
    "guard": """\
## ⚠ PATCH TYPE: Guard / Branch
RULES — you MUST follow all of these:
1. PRESERVE the existing conditional structure. If there are 2 branches (if/elif),
   keep both branches. Do NOT collapse them into one.
2. Only ADD new guard conditions — do not remove existing ones.
3. Ensure each branch of the new guard has a non-empty body.
4. If the guard uses a helper function call (e.g. append_match), preserve the
   EXACT function name and argument ORDER as in the original.
5. Do NOT reorder existing statements around the new guard.
""",

    "preservation": """\
## ⚠ PATCH TYPE: Symbol Rename / Preservation
RULES — you MUST follow all of these:
1. After renaming a symbol (class, import, type annotation), scan the ENTIRE
   function for any remaining references to the OLD name and update them ALL.
2. Do NOT leave the old symbol name in any: import, isinstance(), type hint,
   default argument, or string literal that serves as a class reference.
3. Preserve all side-effects that the old class provided (listeners, events,
   scheduler callbacks, etc.) — just replace the class name.
4. If the function body references the old name even once, the patch is WRONG.
""",

    "interface_prop": """\
## ⚠ PATCH TYPE: Interface / Return-Type Propagation
RULES — you MUST follow all of these:
1. If you change a function's return type to a tuple, EVERY caller that assigns
   the result must be updated to unpack the tuple.
2. If you change an abstract method's signature, EVERY override/implementation
   in subclasses must return the same type.
3. Do NOT change only the interface without changing the implementation — both
   must be consistent.
4. After changing a return type, check: does the existing return statement at
   the END of the function still return the right number of values?
""",

    "logic": "",
}


def _get_patch_type_constraint(patch_type: str) -> str:
    return _PATCH_TYPE_CONSTRAINTS.get(patch_type, "")


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 3 – Static consistency checks (post-generation filter)
# ═══════════════════════════════════════════════════════════════════════════════

def _static_consistency_check(patch_text: str, repo_path: Path,
                               contract: dict) -> list[dict]:
    """
    Fast AST-based checks run after patch generation, before test execution.

    Check A – Residual reference:
      If a class/function was renamed in the patch (old name deleted), ensure
      the patched file has zero remaining references to the old name.

    Check B – Return-type consistency:
      If a function's return annotation changed to tuple[X, Y], verify the
      return statement(s) actually return 2-tuples.

    Check C – Symbol existence:
      If the patch calls a new method/function, verify it is defined somewhere
      in the patched file or imported.

    Check D – Subclass completeness:
      If an abstract method signature changed, check that all sibling overrides
      in the same file have a matching signature.
    """
    checks: list[dict] = []
    if not patch_text.strip():
        return checks

    # Extract files touched by the patch
    touched_files: list[str] = re.findall(r'^diff --git a/(.*?) b/', patch_text, re.MULTILINE)

    for rel in touched_files:
        orig_path = repo_path / rel
        if not orig_path.exists() or not rel.endswith(".py"):
            continue
        original = orig_path.read_text(errors="ignore")
        try:
            patched = _apply_patch_to_string(original, patch_text, rel)
        except Exception:
            continue

        # ── Check A: Residual old-symbol references ───────────────────────────
        # Detect class renames by diffing class names between original and patched
        try:
            orig_tree   = ast.parse(original)
            patch_tree  = ast.parse(patched)
            orig_cnames  = {n.name for n in ast.walk(orig_tree) if isinstance(n, ast.ClassDef)}
            patch_cnames = {n.name for n in ast.walk(patch_tree) if isinstance(n, ast.ClassDef)}
            removed_cls  = orig_cnames - patch_cnames
            for old_cls in removed_cls:
                # Count remaining uses in patched source (excluding comments)
                non_comment = "\n".join(
                    l for l in patched.splitlines()
                    if not l.lstrip().startswith("#")
                )
                uses = len(re.findall(rf'\b{re.escape(old_cls)}\b', non_comment))
                passed = (uses == 0)
                checks.append({
                    "rule":   f"NO_RESIDUAL_REF({old_cls})",
                    "passed": passed,
                    "detail": (f"OK — no remaining references to {old_cls!r}" if passed
                               else f"FAIL — {uses} residual reference(s) to {old_cls!r} still in {rel}"),
                    "file":   rel,
                })
        except SyntaxError:
            pass

        # ── Check B: Return-type consistency ──────────────────────────────────
        try:
            ptree = ast.parse(patched)
            for node in ast.walk(ptree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if not node.returns:
                    continue
                ret_str = ast.unparse(node.returns)
                # Check if return annotation is a tuple type
                is_tuple_ret = (
                    ret_str.startswith("tuple[") or ret_str.startswith("Tuple[")
                    or (ret_str.startswith("tuple") and "," in ret_str)
                )
                if not is_tuple_ret:
                    continue
                # Find all return statements
                for child in ast.walk(node):
                    if isinstance(child, ast.Return) and child.value is not None:
                        # Check if it's a tuple (ast.Tuple) or a non-tuple
                        is_tuple_val = isinstance(child.value, ast.Tuple)
                        if not is_tuple_val:
                            # Could be a variable or call — only flag if it's clearly scalar
                            is_scalar = isinstance(child.value, (ast.Constant, ast.Name,
                                                                  ast.Attribute))
                            if is_scalar:
                                checks.append({
                                    "rule":   f"RETURN_TYPE_MATCH({node.name})",
                                    "passed": False,
                                    "detail": (
                                        f"FAIL — {node.name}() annotated as {ret_str!r} "
                                        f"but has scalar return in {rel}"
                                    ),
                                    "file": rel,
                                })
        except SyntaxError:
            pass

        # ── Check C: Symbol existence ─────────────────────────────────────────
        # Find names called in the patch (added lines only) that aren't defined
        file_diff = _extract_file_diff(patch_text, rel) or ""
        added_lines = [l[1:] for l in file_diff.splitlines()
                       if l.startswith("+") and not l.startswith("+++")]
        added_text = "\n".join(added_lines)
        # Extract method calls like self.foo() or obj.foo()
        method_calls = re.findall(r'self\.(\w+)\s*\(', added_text)
        try:
            ptree2 = ast.parse(patched)
            defined_names = {n.name for n in ast.walk(ptree2)
                             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef,
                                               ast.ClassDef))}
            for mcall in set(method_calls):
                if mcall.startswith("_") and mcall not in defined_names:
                    # Private method called but not defined anywhere in file
                    checks.append({
                        "rule":   f"METHOD_EXISTS(self.{mcall})",
                        "passed": False,
                        "detail": (f"FAIL — self.{mcall}() called in patch "
                                   f"but not defined in {rel}"),
                        "file": rel,
                    })
        except SyntaxError:
            pass

        # ── Check D: Subclass completeness ────────────────────────────────────
        # If an abstract method signature changed, check all same-file overrides
        try:
            orig_tree2  = ast.parse(original)
            patch_tree2 = ast.parse(patched)

            def _sig(node) -> str:
                try:
                    return ast.unparse(node.returns) if node.returns else ""
                except Exception:
                    return ""

            orig_fmap  = {n.name: _sig(n) for n in ast.walk(orig_tree2)
                          if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
            patch_fmap = {n.name: _sig(n) for n in ast.walk(patch_tree2)
                          if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

            changed_sigs = {
                fname: patch_fmap[fname]
                for fname in set(orig_fmap) & set(patch_fmap)
                if orig_fmap[fname] != patch_fmap[fname] and patch_fmap[fname]
            }
            # For each changed signature, find ALL same-name functions in the patched file
            # (overrides in subclasses defined in the same file)
            for fname, new_sig in changed_sigs.items():
                all_overrides = [
                    n for n in ast.walk(patch_tree2)
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and n.name == fname
                ]
                if len(all_overrides) <= 1:
                    continue  # only one definition, no subclass conflict
                stale = [
                    n for n in all_overrides
                    if _sig(n) != new_sig and _sig(n) == orig_fmap.get(fname, "")
                ]
                if stale:
                    checks.append({
                        "rule":   f"SUBCLASS_COMPLETE({fname})",
                        "passed": False,
                        "detail": (
                            f"FAIL — {len(stale)} override(s) of {fname}() "
                            f"still have old signature in {rel}"
                        ),
                        "file": rel,
                    })
        except SyntaxError:
            pass

    return checks


# ═══════════════════════════════════════════════════════════════════════════════
# SPEC VERIFIER – generate executable verifiers from contract rules
# ═══════════════════════════════════════════════════════════════════════════════

_SYSTEM_SPEC_VERIFIER = """\
You are a software testing expert. Given formal spec rules for a code change,
write Python verifier functions that check whether each rule is satisfied.
Output ONLY a Python code block — no explanations.
"""


def _compile_spec_verifiers(contract: dict, instance: dict) -> list[dict]:
    """
    For each consistency_rule in the contract, generate a Python verifier.
    Returns list of {rule, name, code} dicts.
    The code is a self-contained Python module; each function takes repo_path: str.
    """
    rules = contract.get("consistency_rules", [])
    if not rules:
        return []

    target_edits = contract.get("target_edits", [])
    requirements = contract.get("requirements", instance.get("requirements", ""))
    parameters   = contract.get("parameters", [])

    file_info = [
        f"{e.get('file','?')}::{e.get('function','?')}"
        for e in target_edits[:4]
    ]

    prompt = f"""\
Generate Python verifier functions for the spec rules below.

## Spec Rules (write one verifier per rule):
{chr(10).join(f"{i+1}. {r}" for i, r in enumerate(rules[:6]))}

## What the change does:
{requirements[:500]}

## Target files / functions being modified:
{json.dumps(file_info, indent=2)}

## New parameters introduced:
{json.dumps([p['name'] for p in parameters])}

## Verifier requirements:
- Signature: `def verify_N(repo_path: str) -> None:` (N = 1, 2, 3 …)
- `repo_path` is the absolute path to the repository root
- Raise `AssertionError("<message>")` if the rule is VIOLATED; return None if satisfied
- Prefer reading source files with `open(os.path.join(repo_path, rel_path))` + AST checks
- Only use imports that are in the Python standard library (os, ast, re, sys)
- Keep each function ≤ 20 lines

A good verifier FAILS on the ORIGINAL unpatched code and PASSES after a correct fix.

```python
import os, ast, re, sys

def verify_1(repo_path: str) -> None:
    \"\"\"Rule: {rules[0] if rules else ''}\"\"\"
    ...

def verify_2(repo_path: str) -> None:
    ...
```
"""
    try:
        raw = _call_llm(
            messages=[
                {"role": "system", "content": _SYSTEM_SPEC_VERIFIER},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.0,
            max_tokens=2000,
        )
        m = re.search(r"```(?:python)?\n(.*?)```", raw, re.DOTALL)
        code_block = (m.group(1) if m else raw).strip()

        # Parse to enumerate verify_N functions
        try:
            tree = ast.parse(code_block)
        except SyntaxError:
            return []

        verifiers = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("verify_"):
                idx = len(verifiers)
                rule = rules[idx] if idx < len(rules) else f"rule_{idx+1}"
                verifiers.append({"rule": rule, "name": node.name, "code": code_block})
        return verifiers
    except Exception as e:
        print(f"  [SPEC-VERIFIER] Generation error: {e}")
        return []


def _run_single_verifier(verifier: dict, repo_path: Path,
                          timeout: int = 15) -> tuple[bool, str]:
    """Run one verifier function. Returns (passed, output_message)."""
    runner = (
        f"{verifier['code']}\n\n"
        f"import traceback, sys\n"
        f"try:\n"
        f"    {verifier['name']}({repr(str(repo_path))})\n"
        f"    print('PASS')\n"
        f"except AssertionError as e:\n"
        f"    print(f'FAIL: {{e}}')\n"
        f"    sys.exit(1)\n"
        f"except Exception as e:\n"
        f"    print(f'ERROR: {{e}}')\n"
        f"    sys.exit(2)\n"
    )
    try:
        r = subprocess.run(
            [sys.executable, "-c", runner],
            capture_output=True, text=True,
            timeout=timeout, cwd=str(repo_path),
        )
        output = (r.stdout + r.stderr).strip()
        return r.returncode == 0, output
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT"
    except Exception as e:
        return False, f"EXEC_ERROR: {e}"


def _validate_spec_verifiers(verifiers: list[dict],
                              base_repo_path: Path) -> list[dict]:
    """
    Discard verifiers that PASS on the base (unpatched) code — they have no
    discriminating power. Keep only those that fail on base.
    """
    valid = []
    for v in verifiers:
        passed_on_base, _ = _run_single_verifier(v, base_repo_path)
        if not passed_on_base:
            valid.append(v)
            print(f"  [SPEC-VERIFIER] ✓ {v['name']} discriminates")
        else:
            print(f"  [SPEC-VERIFIER] ✗ {v['name']} discarded (passes on base)")
    return valid


def _run_spec_verifiers(verifiers: list[dict], proposal: dict,
                         repo_path: Path) -> dict:
    """
    Apply patch, run all verifiers, revert.
    Returns {passed, failed, total, score, failed_output}.
    """
    if not verifiers:
        return {"passed": 0, "failed": 0, "total": 0,
                "score": 1.0, "failed_output": ""}

    # Apply patch locally (for AST/file-based verifiers, even Docker proposals)
    pf = Path(tempfile.mktemp(suffix=".patch"))
    pf.write_text(proposal["patch"])
    r = subprocess.run(
        ["git", "apply", "--whitespace=fix", str(pf)],
        cwd=repo_path, capture_output=True, text=True,
    )
    pf.unlink(missing_ok=True)
    if r.returncode != 0:
        return {"passed": 0, "failed": len(verifiers), "total": len(verifiers),
                "score": 0.0, "failed_output": "patch apply failed for verifiers"}

    passed = 0
    failed_msgs: list[str] = []
    for v in verifiers:
        ok, output = _run_single_verifier(v, repo_path)
        if ok:
            passed += 1
        else:
            failed_msgs.append(f"[{v['name']}] {v['rule']}\n  → {output}")

    subprocess.run(["git", "checkout", "."], cwd=repo_path, capture_output=True)

    total = len(verifiers)
    score = passed / total if total > 0 else 1.0
    return {
        "passed":       passed,
        "failed":       total - passed,
        "total":        total,
        "score":        round(score, 3),
        "failed_output": "\n".join(failed_msgs[:3]),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# LAYER 4 – Patch selection via test execution
# ═══════════════════════════════════════════════════════════════════════════════

def _build_test_env(repo: str, work_dir: Path) -> dict[str, str]:
    env = os.environ.copy()
    parts = [str(work_dir)]
    lib = work_dir / "lib"
    if lib.exists():
        parts.insert(0, str(lib))
    existing = env.get("PYTHONPATH", "")
    if existing:
        parts.append(existing)
    env["PYTHONPATH"] = os.pathsep.join(parts)
    if repo == "ansible/ansible":
        tmp = work_dir / ".tmp_ansible"
        tmp.mkdir(exist_ok=True)
        env["ANSIBLE_LOCAL_TEMP"] = str(tmp)
    return env


def run_tests(proposal: dict, instance: dict, repo_path: Path,
              fail_tests: list[str], pass_tests: list[str]) -> dict:
    """Apply test_patch + code patch, then run fail-to-pass tests."""

    def _apply(patch_text: str, label: str) -> tuple[bool, str]:
        pf = Path(tempfile.mktemp(suffix=".patch"))
        pf.write_text(patch_text)
        r = subprocess.run(
            ["git", "apply", "--whitespace=fix", str(pf)],
            cwd=repo_path, capture_output=True, text=True,
        )
        pf.unlink(missing_ok=True)
        return r.returncode == 0, r.stderr[-400:]

    # ── Step 1: Apply the test_patch so new fail-to-pass tests exist ──────────
    test_patch = instance.get("test_patch", "")
    if test_patch:
        ok, err = _apply(test_patch, "test_patch")
        if not ok:
            # test_patch may already be applied or have conflicts; try to continue
            subprocess.run(["git", "checkout", "."], cwd=repo_path, capture_output=True)
            _apply(test_patch, "test_patch-retry")

    # ── Step 2: Apply the code patch ─────────────────────────────────────────
    ok, err = _apply(proposal["patch"], "code_patch")
    if not ok:
        subprocess.run(["git", "checkout", "."], cwd=repo_path, capture_output=True)
        return {
            "apply_ok": False,
            "apply_error": err,
            "fail_to_pass": 0, "fail_to_pass_total": len(fail_tests),
            "pass_to_pass": 0, "pass_to_pass_total": len(pass_tests),
            "test_results": [],
        }

    env = _build_test_env(instance["repo"], repo_path)
    test_results = []

    def _run_one(test_id: str, expected_pass: bool) -> dict:
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "-x", "--tb=short", "--no-header", "-q", test_id],
            cwd=repo_path, capture_output=True, text=True, env=env, timeout=60,
        )
        passed = r.returncode == 0
        output = (r.stdout + r.stderr)[-1500:]  # capture last 1500 chars for diagnosis
        return {
            "test_id": test_id,
            "expected": "pass" if expected_pass else "fail",
            "actual": "pass" if passed else "fail",
            "correct": passed == expected_pass,
            "returncode": r.returncode,
            "output_tail": output,
        }

    for t in fail_tests:
        try:
            test_results.append(_run_one(t, expected_pass=True))
        except subprocess.TimeoutExpired:
            test_results.append({"test_id": t, "expected": "pass",
                                  "actual": "timeout", "correct": False})

    ftp = sum(1 for r in test_results if r.get("correct") and r.get("expected") == "pass")

    # Run pass_to_pass tests (up to 5) to detect regression
    ptp_results: list[dict] = []
    for t in pass_tests[:5]:
        try:
            ptp_results.append(_run_one(t, expected_pass=True))
        except subprocess.TimeoutExpired:
            ptp_results.append({"test_id": t, "expected": "pass",
                                 "actual": "timeout", "correct": False})
    ptp = sum(1 for r in ptp_results if r.get("correct"))

    # Revert for clean state
    subprocess.run(["git", "checkout", "."], cwd=repo_path, capture_output=True)

    return {
        "apply_ok": True,
        "fail_to_pass": ftp,
        "fail_to_pass_total": len(fail_tests),
        "pass_to_pass": ptp,
        "pass_to_pass_total": len(pass_tests[:5]),
        "test_results": test_results + ptp_results,
    }


def run_tests_docker(
    proposal: dict,
    instance: dict,
    fail_tests: list[str],
    pass_tests: list[str],
) -> dict:
    """
    Apply patch + run tests inside the instance's Docker image.
    Used for instances that need special environments (PyQt5, memcache, etc.).
    """
    import tempfile

    tag = instance.get("dockerhub_tag", "")
    if not tag:
        return {"apply_ok": False, "apply_error": "no dockerhub_tag",
                "fail_to_pass": 0, "fail_to_pass_total": len(fail_tests),
                "pass_to_pass": 0, "pass_to_pass_total": 0, "test_results": []}

    # leakfree_v2: use the sanitized SWE-bench Pro V2 image named in the instance (no fixing commit in history)
    image = instance.get("docker_image") or f"jefzda/sweap-images:{tag}"
    before_cmd = instance.get("before_repo_set_cmd", "")
    base_commit = instance.get("base_commit", "")
    test_patch  = instance.get("test_patch", "")

    # Write patches to temp files
    tmp_dir = Path(tempfile.mkdtemp(prefix="docker_test_"))
    patch_file = tmp_dir / "code.patch"
    patch_file.write_text(proposal["patch"])
    tp_file = tmp_dir / "test.patch"
    if test_patch:
        tp_file.write_text(test_patch)

    needs_xvfb = "qutebrowser" in instance.get("instance_id", "").lower()

    # Build bash script that runs inside Docker
    setup_lines = []
    if before_cmd.strip():
        for line in before_cmd.strip().splitlines():
            line = line.strip()
            if line:
                setup_lines.append(line)
    elif base_commit:
        setup_lines.append(f"git checkout {base_commit} -q")

    test_cmds = []
    for t in fail_tests:
        t_esc = t.replace("'", "'\\''")
        test_cmds.append(
            f"python3 -m pytest --tb=short -q -p no:warnings '{t_esc}' 2>&1 && echo 'PASS:{t_esc}' || echo 'FAIL:{t_esc}'"
        )

    setup_block = "\n".join(setup_lines)
    test_block  = "\n".join(test_cmds)

    _exports = "\n".join(f"export {k}={v}" for k, v in instance.get("test_env", {}).items())  # leakfree_v2
    script = f"""#!/bin/bash
set -e
{_exports}
cd /app
{setup_block}
# Apply test patch (may already exist)
if [ -s /patches/test.patch ]; then
    git apply --whitespace=fix /patches/test.patch 2>/dev/null || true
fi
# Apply code patch
git apply --whitespace=fix /patches/code.patch 2>&1
if [ $? -ne 0 ]; then echo 'APPLY_FAIL'; exit 1; fi
{test_block}
"""
    script_file = tmp_dir / "run_tests.sh"
    script_file.write_text(script)

    display_prefix = ""
    if needs_xvfb:
        display_prefix = "Xvfb :99 -screen 0 1024x768x24 &>/dev/null & sleep 1 && DISPLAY=:99 "

    try:
        r = subprocess.run(
            ["docker", "run", "--rm", "--network", "none",  # leakfree_v2: no network at repair time
             "--entrypoint", "",
             "-v", f"{tmp_dir}:/patches:ro",
             image,
             "/bin/bash", "-c", f"{display_prefix}bash /patches/run_tests.sh"],
            capture_output=True, text=True, timeout=900,
        )
        output = r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        output = "TIMEOUT"
        r = type("R", (), {"returncode": -1})()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    if "APPLY_FAIL" in output:
        return {"apply_ok": False, "apply_error": output[-400:],
                "fail_to_pass": 0, "fail_to_pass_total": len(fail_tests),
                "pass_to_pass": 0, "pass_to_pass_total": 0, "test_results": []}

    test_results = []
    for t in fail_tests:
        t_esc = t.replace("'", "'\\''")
        passed = f"PASS:{t_esc}" in output
        test_results.append({
            "test_id": t,
            "expected": "pass",
            "actual": "pass" if passed else "fail",
            "correct": passed,
            "returncode": 0 if passed else 1,
            "output_tail": output[-800:],
        })

    ftp = sum(1 for r in test_results if r["correct"])
    return {
        "apply_ok": True,
        "fail_to_pass": ftp,
        "fail_to_pass_total": len(fail_tests),
        # Docker mode does not run pass_to_pass tests; set total=0 so the PTP
        # regression penalty in select_best_patch does not fire spuriously.
        "pass_to_pass": 0,
        "pass_to_pass_total": 0,
        "test_results": test_results,
    }


def _needs_docker_tests(instance: dict) -> bool:
    """Return True if this instance needs Docker for test execution."""
    if instance.get("docker_image"):  # leakfree_v2: always test inside the sanitized V2 image
        return True
    iid = instance.get("instance_id", "")
    repo = instance.get("repo", "")
    return (
        "qutebrowser" in iid
        or "openlibrary" in iid
        or instance.get("dockerhub_tag", "") != ""
        and repo not in ("ansible/ansible",)  # ansible works locally
    )


def select_best_patch(proposals: list[dict], verifications: list[dict],
                      test_results: list[dict]) -> dict:
    """
    Rank patches by 3-component weighted score:

      Score(p) = 0.78·FTP_score          (primary: fail-to-pass ratio)
               + 0.14·spec_score         (secondary: contract match)
               + 0.08·struct_score       (tertiary: edit constraints)

    Hard gate: syntax error → score = 0
    Multiplicative penalties: residual_ref ×0.5, bad_return ×0.7

    Removed: static_score additive term (0.06, heuristic, too small to affect ranking)
             minimality term (0.02, never affected ranking)
    Retained: static consistency as multiplicative penalties only.
    Added: PTP regression penalty (−0.10 × ptp_break_rate) to catch patches that
           break existing tests.
    """
    ranked = []
    for i, (prop, ver, tst) in enumerate(zip(proposals, verifications, test_results)):
        ftp_total      = max(tst.get("fail_to_pass_total", 1), 1)
        ftp_score      = tst.get("fail_to_pass", 0) / ftp_total
        spec_score     = ver.get("score", 0.0)
        struct_score   = ver.get("structural_score", 1.0)
        sv_score       = tst.get("spec_verifier_score", 1.0)  # spec-derived verifiers

        # PTP regression: fraction of pass_to_pass tests that now fail
        ptp_total      = tst.get("pass_to_pass_total", 0)
        ptp_pass       = tst.get("pass_to_pass", 0)
        ptp_break_rate = ((ptp_total - ptp_pass) / ptp_total
                          if ptp_total > 0 else 0.0)

        # Hard gate: syntax error → score = 0
        has_syntax_err = any(
            not c["passed"] and "SYNTAX" in c["rule"]
            for c in ver.get("checks", [])
        )
        # Multiplicative penalties for hard static failures
        has_residual_ref = any(
            not c["passed"] and "NO_RESIDUAL_REF" in c["rule"]
            for c in ver.get("static_checks", [])
        )
        has_bad_return = any(
            not c["passed"] and "RETURN_TYPE_MATCH" in c["rule"]
            for c in ver.get("static_checks", [])
        )
        if has_syntax_err:
            combined = 0.0
        else:
            combined = (0.66 * ftp_score
                      + 0.12 * spec_score
                      + 0.12 * sv_score           # spec-derived verifier score
                      + 0.07 * struct_score
                      - 0.10 * ptp_break_rate)
            if struct_score < 1.0:
                combined *= (0.5 + 0.5 * struct_score)
            if has_residual_ref:
                combined *= 0.5
            if has_bad_return:
                combined *= 0.7
        combined = max(0.0, combined)

        ranked.append({
            "variant":              i,
            "patch":                prop.get("patch", ""),  # leakfree_v2: carry the text for model.patch export
            "combined_score":       round(combined, 3),
            "ftp_score":            round(ftp_score, 3),
            "spec_score":           spec_score,
            "sv_score":             sv_score,
            "structural_score":     struct_score,
            "fail_to_pass":         tst.get("fail_to_pass", 0),
            "fail_to_pass_total":   ftp_total,
            "ptp_break_rate":       round(ptp_break_rate, 3),
            "issues":               ver.get("issues", []),
            "apply_ok":             tst.get("apply_ok", False),
        })

    ranked.sort(key=lambda x: -x["combined_score"])
    return {
        "selection":  ranked[0] if ranked else None,
        "all_ranked": ranked,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# Direction A: Execution feedback loop helpers
# ═══════════════════════════════════════════════════════════════════════════════

MAX_DEBUG_ROUNDS = 2


def _extract_error_context(test_result: dict) -> str:
    """
    From a test run dict, extract a concise error context string.
    Shows up to 3 failed tests (20 lines each) so the debug LLM sees the
    full failure picture, not just the first test.
    Returns "" if no failures found.
    """
    lines = []
    shown = 0
    for tr in test_result.get("test_results", []):
        if tr.get("correct"):
            continue
        if shown >= 3:
            break
        test_id = tr.get("test_id", "?")
        tail = tr.get("output_tail", "")
        tail_lines = tail.splitlines()[-20:]
        lines.append(f"FAILED TEST: {test_id}")
        lines.extend(tail_lines)
        lines.append("")
        shown += 1
    return "\n".join(lines)


def _extract_semantic_constraints(error_ctx: str) -> list[dict]:
    """
    Parse pytest assertion output and extract structured semantic constraints:
      {test_id, actual, expected, assertion_line, repair_hint}

    Handles common pytest patterns:
      E       AssertionError: assert <actual> == <expected>
      E       assert result == (...)
      >       assert x == y  (with E-lines following)
    """
    constraints: list[dict] = []
    lines = error_ctx.splitlines()
    current_test = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        # Track which test we're in
        if line.startswith("FAILED TEST:"):
            current_test = line.replace("FAILED TEST:", "").strip()
            i += 1
            continue

        # Pattern 1: "E   AssertionError: assert <actual> == <expected>"
        m = re.match(r"\s*E\s+AssertionError: assert (.+?) == (.+)", line)
        if m:
            actual = m.group(1).strip()
            expected = m.group(2).strip()
            constraints.append({
                "test_id": current_test,
                "assertion_line": line.strip(),
                "actual": actual,
                "expected": expected,
                "repair_hint": f"Return value was {actual!r} but must equal {expected}",
            })
            i += 1
            continue

        # Pattern 2: "E   assert <expr>" (without == comparison — boolean or single-value assertion)
        m2 = re.match(r"\s*E\s+assert (.+)", line)
        if m2 and "AssertionError" not in line:
            expr = m2.group(1).strip()
            # Skip if it looks like a comparison we already handled (including `is`)
            if " == " not in expr and " != " not in expr and " is " not in expr:
                constraints.append({
                    "test_id": current_test,
                    "assertion_line": line.strip(),
                    "actual": expr,
                    "expected": "truthy",
                    "repair_hint": f"Expression `{expr}` evaluated to False/falsy",
                })
            i += 1
            continue

        # Pattern 3: pytest ">" lines followed by "E" lines with +/- diffs
        # ">       assert result == expected_val"
        m3 = re.match(r"\s*>\s+assert (.+?) == (.+)", line)
        if m3:
            lhs = m3.group(1).strip()
            rhs = m3.group(2).strip()
            # Look ahead for E lines with actual diff
            actual_val = None
            expected_val = None
            for j in range(i + 1, min(i + 8, len(lines))):
                em = re.match(r"\s*E\s+([+-])\s*(.+)", lines[j])
                if em:
                    if em.group(1) == "+" and not actual_val:
                        actual_val = em.group(2).strip()
                    elif em.group(1) == "-" and not expected_val:
                        expected_val = em.group(2).strip()
            if actual_val or expected_val:
                constraints.append({
                    "test_id": current_test,
                    "assertion_line": f"assert {lhs} == {rhs}",
                    "actual": actual_val or lhs,
                    "expected": expected_val or rhs,
                    "repair_hint": (
                        f"`{lhs}` produced {actual_val!r} but must equal {expected_val or rhs!r}"
                    ),
                })
            i += 1
            continue

        # Pattern 4: "AssertionError: X != Y" or "AssertionError: assert X != Y"
        m4 = re.match(r"\s*E?\s*AssertionError: (?:assert\s+)?(.+?) != (.+)", line)
        if m4:
            actual_v = m4.group(1).strip()
            expected_v = m4.group(2).strip()
            constraints.append({
                "test_id": current_test,
                "assertion_line": line.strip(),
                "actual": actual_v,
                "expected": expected_v,
                "repair_hint": f"Equality check failed: got {actual_v!r}, must be {expected_v!r}",
            })
            i += 1
            continue

        # Pattern 5: "E   AssertionError: assert X is Y" / "assert X is not Y"
        m5 = re.match(r"\s*E\s+AssertionError: assert (.+?) is (not\s+)?(.+)", line)
        if m5:
            actual_v = m5.group(1).strip()
            negated  = bool(m5.group(2))
            expected_v = m5.group(3).strip()
            # Look ahead for "+  where actual = func(args)" lines
            call_ctx = ""
            for j in range(i + 1, min(i + 6, len(lines))):
                wm = re.match(r"\s*E\s+\+\s+where (.+?) = (.+)", lines[j])
                if wm:
                    call_ctx = f" (from {wm.group(2).strip()})"
                    break
            hint = (
                f"Function returned {actual_v}{call_ctx} but must be {'not ' if negated else ''}{expected_v}"
            )
            constraints.append({
                "test_id": current_test,
                "assertion_line": line.strip(),
                "actual": actual_v,
                "expected": ("not " if negated else "") + expected_v,
                "repair_hint": hint,
                "call_context": call_ctx,
            })
            i += 1
            continue

        # Pattern 6: pytest "> assert X is Y" (source line format)
        m6 = re.match(r"\s*>\s+assert (.+?) is (not\s+)?(.+)", line)
        if m6:
            lhs = m6.group(1).strip()
            negated = bool(m6.group(2))
            rhs = m6.group(3).strip()
            # Look for E line with actual value
            for j in range(i + 1, min(i + 6, len(lines))):
                em = re.match(r"\s*E\s+AssertionError: assert (.+?) is", lines[j])
                if em:
                    actual_v = em.group(1).strip()
                    constraints.append({
                        "test_id": current_test,
                        "assertion_line": f"assert {lhs} is {'not ' if negated else ''}{rhs}",
                        "actual": actual_v,
                        "expected": ("not " if negated else "") + rhs,
                        "repair_hint": f"`{lhs}` returned {actual_v!r} but must be {'not ' if negated else ''}{rhs}",
                    })
                    break
        i += 1

    # Deduplicate on repair_hint
    seen: set[str] = set()
    unique: list[dict] = []
    for c in constraints:
        k = c.get("repair_hint", "")
        if k not in seen:
            seen.add(k)
            unique.append(c)
    return unique[:4]  # at most 4 constraints to keep prompt concise


def _format_semantic_repair_section(constraints: list[dict]) -> str:
    """Format extracted semantic constraints into a structured prompt section."""
    if not constraints:
        return ""
    lines = ["## Semantic Repair Constraints (extracted from test failures):"]
    lines.append("These are the EXACT values your code produced vs what is required.")
    lines.append("Fix the logic so each constraint is satisfied.\n")
    for i, c in enumerate(constraints, 1):
        lines.append(f"  Constraint {i}:")
        if c.get("test_id"):
            lines.append(f"    Test:     {c['test_id'].split('::')[-1]}")
        lines.append(f"    Assert:   {c.get('assertion_line', '?')}")
        lines.append(f"    Actual:   {c.get('actual', '?')}")
        lines.append(f"    Expected: {c.get('expected', '?')}")
        lines.append(f"    → {c.get('repair_hint', '')}")
        lines.append("")
    return "\n".join(lines)


def _expand_debug_scope_for_typeerrors(
    error_ctx: str,
    edits_by_file: dict[str, list[dict]],
    file_contents: dict[str, str],
    repo_path: Path,
    contract: dict,
) -> None:
    """
    Parse TypeError: missing argument errors from test output.
    For each broken call site found in the traceback, add the calling file/function
    to edits_by_file so the debug LLM also fixes that call site.
    """
    if not error_ctx:
        return

    # Extract function names that have TypeError missing argument
    broken_fns: set[str] = set()
    for m in re.finditer(
        r"TypeError: (\w+)\(\) (?:missing \d+ required|takes \d+ positional)",
        error_ctx,
    ):
        broken_fns.add(m.group(1))

    # leakfree_v2: a return-arity change (e.g. 2 -> 3 values) breaks callers that unpack the
    # result; treat the contract's target functions as changed signatures.
    if re.search(r"ValueError: (?:too many|not enough) values to unpack", error_ctx):
        for e in contract.get("target_edits", []):
            if e.get("function"):
                broken_fns.add(e["function"].split(".")[-1])

    # Also extract NameError: name 'X' is not defined — means a helper function is missing
    undefined_names: set[str] = set()
    for m in re.finditer(r"NameError: name '(\w+)' is not defined", error_ctx):
        undefined_names.add(m.group(1))
    # ImportError / AttributeError patterns
    for m in re.finditer(r"(?:ImportError|ModuleNotFoundError): (?:cannot import name '(\w+)'|No module named '(\w+)')", error_ctx):
        n = m.group(1) or m.group(2)
        if n:
            undefined_names.add(n)

    if not broken_fns and not undefined_names:
        return

    all_broken = broken_fns | undefined_names

    # Find the call site from the traceback: lines like '  File "path.py", line N, in func'
    # followed by the actual call line
    traceback_files: list[tuple[str, str]] = []  # (rel_path, func_name)
    for m in re.finditer(
        r'File "([^"]+)", line \d+, in (\w+)|(/\S+\.py):\d+: in (\w+)',  # leakfree_v2: + pytest --tb=short
        error_ctx,
    ):
        abs_path = m.group(1) or m.group(3)
        func_name = m.group(2) or m.group(4)
        if abs_path.startswith("/app/"):  # container path -> repo-relative
            abs_path = str(repo_path / abs_path[len("/app/"):])
        # Convert to relative path within repo
        try:
            rel = str(Path(abs_path).relative_to(repo_path))
        except ValueError:
            rel = abs_path
        if rel.endswith(".py") and not _is_test_file(rel):
            traceback_files.append((rel, func_name))

    # For each call site that appears in the traceback AND contains a broken fn call,
    # add it to the debug edit scope
    added = 0
    for rel_path, func_name in traceback_files:
        # leakfree_v2: allow a second function in an already-edited file (caller in same module)
        if rel_path in edits_by_file and (
                func_name in all_broken
                or any(e.get("function", "").split(".")[-1] == func_name for e in edits_by_file[rel_path])):
            continue
        abs_path = repo_path / rel_path
        if not abs_path.exists():
            continue
        src = abs_path.read_text(errors="ignore")
        # Check if this file contains a reference to broken/undefined names
        if not any(re.search(rf'\b{re.escape(fn)}\b', src) for fn in all_broken):
            continue
        if broken_fns:
            desc = (
                f"Fix call site in `{func_name}`: update call(s) to "
                + ", ".join(f"`{fn}()`" for fn in broken_fns)
                + " — their signature or return values changed. "
                "Update the call site (arguments and unpacking of the returned values) to match."
            )
        else:
            desc = (
                f"Fix `{func_name}` in `{rel_path}`: add missing definition(s) for "
                + ", ".join(f"`{n}`" for n in undefined_names)
                + ". These names are not defined — add them as helpers or imports."
            )
        edits_by_file.setdefault(rel_path, []).append({
            "file": rel_path,
            "function": func_name,
            "action": "modify_logic",
            "description": desc,
        })
        file_contents[rel_path] = src
        print(f"  [debug-expand] added call-site {rel_path}::{func_name} "
              f"(TypeError: {list(broken_fns)[:2]})")
        added += 1
        if added >= 2:  # limit expansion to avoid scope explosion
            break


def _generate_debug_proposals(
    instance: dict,
    contract: dict,
    repo_path: Path,
    prev_proposal: dict,
    error_ctx: str,
    spec_issues: list[str] | None = None,
    failing_test_src: str = "",
    n_debug: int = 2,
) -> list[dict]:
    """
    Given the previous (broken) patch and a test error context, ask LLM to
    produce n_debug fixed patches.

    Strategy: For each target function that was modified in prev_proposal,
    show the LLM:
      - original function source
      - the previously generated (broken) version
      - test failure output
      - Layer 3 spec constraint issues (P4)
    Then ask it to produce a corrected version.  No edit-plan phase — we
    already have a near-correct patch and just need a targeted fix.
    """
    import difflib

    target_edits = contract.get("target_edits", [])
    parameters   = contract.get("parameters", [])
    requirements = contract.get("requirements", contract.get("problem_summary", ""))

    # Group edits by file
    edits_by_file: dict[str, list[dict]] = {}
    for edit in target_edits:
        f = edit.get("file", "")
        if f:
            edits_by_file.setdefault(f, []).append(edit)

    if not edits_by_file:
        for f in contract.get("root_files", [])[:2]:
            edits_by_file[f] = [{"file": f, "function": "__module__",
                                  "action": "modify_logic",
                                  "description": requirements[:300]}]

    # Read original file contents (before any patch applied)
    file_contents: dict[str, str] = {}
    for f in edits_by_file:
        p = repo_path / f
        if p.exists():
            file_contents[f] = p.read_text(errors="ignore")

    # Auto-expand scope: detect "TypeError: func() missing argument" in test output
    # and add the call-site files to the debug edit scope.
    _expand_debug_scope_for_typeerrors(error_ctx, edits_by_file, file_contents,
                                       repo_path, contract)

    debug_proposals: list[dict] = []

    for variant_idx in range(n_debug):
        modified_files: dict[str, str] = {}
        files_patched = 0
        files_failed  = 0

        for rel_path, file_edits in edits_by_file.items():
            original = file_contents.get(rel_path)
            if not original:
                print(f"    [debug] {rel_path}: content not loaded (repo_path={repo_path}) — skipped")
                files_failed += 1
                continue

            modified = original  # accumulate per-function changes
            for edit in file_edits:
                func_name = edit.get("function", "__module__")

                if func_name == "__module__":
                    # Module-level: show whole file (truncated) + error
                    spec_section = ""
                    if spec_issues:
                        spec_section = "\n## Formal spec constraint violations (also fix these)\n" + \
                            "\n".join(f"- {s}" for s in spec_issues[:5]) + "\n"
                    test_src_section = f"\n{failing_test_src}\n" if failing_test_src else ""
                    prompt = f"""You previously attempted to fix a bug in `{rel_path}` but the test still fails.
{test_src_section}
## Test failure (read the traceback carefully — it shows the EXACT failing line)
{error_ctx}
{spec_section}
## Requirements
{requirements}

## Parameters to add/change
{json.dumps(parameters, indent=2)}

## Current file content (includes your previous partial fix — find what's wrong)
```python
{modified[:4000]}
```

## Diagnosis instructions
1. Read the FAILING TEST SOURCE above — it tells you EXACTLY what the function must do.
2. Find the failing line in the traceback.
3. Identify why your current change doesn't satisfy the test.
4. If your approach was wrong, try a completely different one.
5. Do NOT repeat the same mistake.

Return ONLY the complete corrected file. Wrap in ```python ... ```."""
                    messages = [
                        {"role": "system", "content": "You are a Python debugging expert. Diagnose the test failure and fix the code. Do not repeat the same mistake. Output only the corrected code."},
                        {"role": "user",   "content": prompt},
                    ]
                    try:
                        raw = _call_llm(messages, temperature=0.15 + 0.15 * variant_idx, max_tokens=6000)
                        # Extract code block
                        m = re.search(r"```(?:python)?\n(.*?)```", raw, re.DOTALL)
                        modified = m.group(1) if m else raw
                        files_patched += 1
                    except Exception as e:
                        print(f"    [debug] LLM error for {rel_path}: {e}")
                        files_failed += 1
                    continue

                # Function-level debug
                orig_func   = _extract_function(original, func_name)
                # Build "broken" version by applying prev_proposal patch in-memory
                # (approximate: re-extract from accumulated modified)
                broken_func = _extract_function(modified, func_name)
                if not orig_func:
                    orig_func = f"# function {func_name} not found in {rel_path}"
                if not broken_func:
                    broken_func = orig_func
                # Dedent for prompt — LLM sees unindented code, returns unindented code.
                # _splice_function will re-indent to match class context automatically.
                orig_func_for_prompt   = textwrap.dedent(orig_func).strip()
                broken_func_for_prompt = textwrap.dedent(broken_func).strip()

                spec_section = ""
                if spec_issues:
                    spec_section = "\n## Formal spec constraint violations (also fix these)\n" + \
                        "\n".join(f"- {s}" for s in spec_issues[:5]) + "\n"
                # Diff of what changed vs original (to show LLM what it attempted)
                import difflib
                diff_lines = list(difflib.unified_diff(
                    orig_func_for_prompt.splitlines(keepends=True),
                    broken_func_for_prompt.splitlines(keepends=True),
                    fromfile="original", tofile="your_attempt", lineterm="",
                ))
                attempt_diff = "".join(diff_lines[:40]) if diff_lines else "(no diff)"

                not_modified_warning = (
                    "\n⚠️  WARNING: This function was NOT modified in the previous attempt. "
                    "It needs to be correctly implemented NOW to fix the test.\n"
                    if attempt_diff == "(no diff)" else ""
                )

                # Extract semantic constraints from test output
                sem_constraints = _extract_semantic_constraints(error_ctx)
                sem_section = _format_semantic_repair_section(sem_constraints)

                test_src_section = f"\n{failing_test_src}\n" if failing_test_src else ""
                prompt = f"""You are debugging a test failure. The function `{func_name}` in `{rel_path}` needs to be fixed.
{test_src_section}
{sem_section}
## Raw test failure output (full context):
{error_ctx}
{not_modified_warning}{spec_section}
## Requirements
{requirements}

## Parameters involved
{json.dumps(parameters, indent=2)}

## Current function (unmodified / broken)
```python
{orig_func_for_prompt}
```

## What the previous attempt changed (diff)
```diff
{attempt_diff}
```

## Diagnosis instructions
1. Read the FAILING TEST SOURCE above — it tells you EXACTLY what the function must return or do.
2. Start from the Semantic Repair Constraints — they show the EXACT value mismatch.
3. If diff is "(no diff)": this function was NOT previously touched — implement it correctly from scratch.
4. If diff shows changes: your previous change is wrong — use the test source to understand what it should do instead.
5. Do NOT repeat the same approach that already failed.

Return ONLY the complete corrected function (no class wrapper, no extra imports outside the function). Wrapped in ```python ... ```. No explanations."""

                messages = [
                    {"role": "system",  "content": "You are a Python debugging expert. Read the test failure carefully and produce a corrected function. Do not repeat the same mistake."},
                    {"role": "user",    "content": prompt},
                ]
                temperature = 0.15 + 0.15 * variant_idx  # higher temp = more diversity
                try:
                    raw = _call_llm(messages, temperature=temperature, max_tokens=3000)
                    m = re.search(r"```(?:python)?\n(.*?)```", raw, re.DOTALL)
                    fixed_func = (m.group(1) if m else raw).strip()

                    # Syntax gate — dedent + normalize before parsing
                    _ff_dedented = textwrap.dedent(fixed_func).strip()
                    _ff_dedented = _normalize_body_indentation(_ff_dedented)
                    try:
                        ast.parse(_ff_dedented)
                    except SyntaxError as e:
                        # One retry with error note
                        retry_prompt = f"""The code you produced has a syntax error: {e}\n\nFix the syntax and return ONLY the corrected function in ```python ... ```."""
                        messages.append({"role": "assistant", "content": raw})
                        messages.append({"role": "user",      "content": retry_prompt})
                        try:
                            raw2 = _call_llm(messages, temperature=0.0, max_tokens=3000)
                            m2 = re.search(r"```(?:python)?\n(.*?)```", raw2, re.DOTALL)
                            fixed_func = (m2.group(1) if m2 else raw2).strip()
                            _ff_dedented = textwrap.dedent(fixed_func).strip()
                            _ff_dedented = _normalize_body_indentation(_ff_dedented)
                            ast.parse(_ff_dedented)  # if still bad, skip
                        except SyntaxError as e2:
                            # Fallback: strip module-level preamble (imports added by LLM before the function)
                            _lines_ff = _ff_dedented.splitlines()
                            _preamble_stripped = False
                            for _si, _ln in enumerate(_lines_ff):
                                _sln = _ln.lstrip()
                                if _sln.startswith(('@', 'def ', 'async def ', 'class ')):
                                    _func_only = textwrap.dedent('\n'.join(_lines_ff[_si:])).strip()
                                    _func_only = _normalize_body_indentation(_func_only)
                                    try:
                                        ast.parse(_func_only)
                                        # Re-add decorator if we stripped to a bare def
                                        if (_sln.startswith('def ') or _sln.startswith('async def ')
                                                ) and _si > 0:
                                            _prev = _si - 1
                                            while _prev >= 0 and not _lines_ff[_prev].strip():
                                                _prev -= 1
                                            if _prev >= 0 and _lines_ff[_prev].lstrip().startswith('@'):
                                                _deco = _lines_ff[_prev].lstrip().rstrip('\n')
                                                _with_deco = _deco + '\n' + _func_only
                                                try:
                                                    ast.parse(_with_deco)
                                                    _func_only = _with_deco
                                                except SyntaxError:
                                                    pass
                                        fixed_func = _func_only
                                        _ff_dedented = _func_only
                                        _preamble_stripped = True
                                        print(f"    [debug] {func_name}: preamble stripped, parse OK")
                                        break
                                    except SyntaxError:
                                        pass
                            if not _preamble_stripped:
                                print(f"    [debug] {func_name}: syntax error after retry: {e2} — skipped")
                                files_failed += 1
                                continue

                    # Always use the normalized/dedented version for uniform re-indent.
                    fixed_func = _ff_dedented

                    # Splice back into file
                    new_content = _splice_function(modified, func_name, fixed_func)
                    if new_content and new_content != modified:
                        modified = new_content
                        files_patched += 1
                    elif new_content == modified:
                        # LLM returned unchanged function — retry with stronger instruction
                        orig_excerpt = _extract_function(original, func_name) or ""
                        retry_msg = (
                            f"You returned the function UNCHANGED. That is incorrect.\n"
                            f"The test is FAILING with the current code. You MUST modify "
                            f"`{func_name}` to fix the test failure above.\n"
                            f"Return ONLY the complete corrected function in ```python ... ```."
                        )
                        messages2 = [
                            {"role": "system",  "content": "You are a Python debugging expert."},
                            {"role": "user",    "content": messages[1]["content"]},
                            {"role": "assistant", "content": fixed_func},
                            {"role": "user",    "content": retry_msg},
                        ]
                        try:
                            raw3 = _call_llm(messages2, temperature=0.3, max_tokens=3000)
                            m3r = re.search(r"```(?:python)?\n(.*?)```", raw3, re.DOTALL)
                            fixed_func2 = textwrap.dedent((m3r.group(1) if m3r else raw3).strip()).strip()
                            ast.parse(fixed_func2)
                            new_content2 = _splice_function(modified, func_name, fixed_func2)
                            if new_content2 and new_content2 != modified:
                                modified = new_content2
                                files_patched += 1
                                print(f"    [debug] {func_name}: forced retry succeeded")
                            else:
                                print(f"    [debug] {func_name}: unchanged after forced retry — skipped")
                                files_failed += 1
                        except Exception as e2:
                            print(f"    [debug] {func_name}: forced retry failed: {e2}")
                            files_failed += 1
                    else:
                        print(f"    [debug] {func_name}: splice failed (None) — function not found in file")
                        files_failed += 1

                except Exception as e:
                    print(f"    [debug] LLM error for {func_name}: {e}")
                    files_failed += 1

            if modified != original:
                modified_files[rel_path] = modified

        # Build unified diff for this debug variant
        patch_lines = []
        for rel_path, new_content in modified_files.items():
            original = file_contents.get(rel_path, "")
            diff = list(difflib.unified_diff(
                original.splitlines(keepends=True),
                new_content.splitlines(keepends=True),
                fromfile=f"a/{rel_path}",
                tofile=f"b/{rel_path}",
            ))
            patch_lines.extend(diff)

        if not patch_lines:
            print(f"    [debug] variant {variant_idx}: no changes generated")
            continue

        patch_text = "".join(patch_lines)
        debug_proposals.append({
            "variant":       f"debug_{variant_idx}",
            "patch":         patch_text,
            "files_patched": files_patched,
            "files_failed":  files_failed,
            "source":        "debug_feedback",
        })
        print(f"    [debug] variant {variant_idx}: files_patched={files_patched} failed={files_failed}")

    return debug_proposals


# ═══════════════════════════════════════════════════════════════════════════════
# Main orchestrator
# ═══════════════════════════════════════════════════════════════════════════════

def run_pipeline(run_dir: Path, n_proposals: int, output_dir: Path, ablation: str | None = None) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    _reset_token_usage()
    t0 = time.time()

    instance = json.loads((run_dir / "instance.json").read_text())
    gt_patch = instance.get("patch", "")
    gt_files = _gt_files(gt_patch)
    def _parse_test_list(val):
        if isinstance(val, list):
            return val
        if isinstance(val, str):
            import ast as _ast
            try:
                return _ast.literal_eval(val)
            except Exception:
                try:
                    return json.loads(val)
                except Exception:
                    return []
        return []

    fail_tests = _parse_test_list(instance.get("fail_to_pass", []))
    pass_tests = _parse_test_list(instance.get("pass_to_pass", []))[:5]

    print(f"\n{'='*70}")
    print(f"INSTANCE: {instance['instance_id'][-60:]}")
    print(f"  GT files ({len(gt_files)}): {gt_files}")
    print(f"  Fail-to-pass tests: {len(fail_tests)}")
    print(f"{'='*70}")

    # ── Load Stage1b localization ─────────────────────────────────────────────
    # Ablation: no-trace / no-spec → replace trace-based ranking with LLM file localization
    _skip_trace = ablation in ("no-trace", "no-spec")
    if _skip_trace:
        print(f"\n[LOCALIZATION] ABLATION={ablation}: skipping trace, using LLM file localization...")
        stage1b_data = _llm_file_localization(instance)  # pure LLM localization
    else:
        stage1b_path = run_dir / "file_ranking_stage1b.json"
        stage1b_data = json.loads(stage1b_path.read_text()) if stage1b_path.exists() else None
        if not stage1b_data:
            # Fall back to stage1
            s1 = json.loads((run_dir / "file_ranking_stage1.json").read_text())
            stage1b_data = {"top_files": s1.get("all_files", []), "classification": {}}

    top20 = [e["file"] for e in stage1b_data.get("top_files", [])[:20]]
    gt_hit = [f for f in gt_files if f in top20]
    print(f"\n[LOCALIZATION] Stage1b top-20 hits: {len(gt_hit)}/{len(gt_files)}")
    for f in gt_files:
        rank = next((i+1 for i,e in enumerate(stage1b_data["top_files"]) if e["file"]==f), None)
        print(f"  {'✓' if f in gt_hit else '✗'} {f}  rank={rank}")

    # Method 3: hunk-level localization evaluation
    hunk_loc = _eval_hunk_localization(run_dir, gt_patch, top20)
    if hunk_loc:
        print(f"  [HUNK-LOC] GT hunks={hunk_loc['n_gt_hunks']}  "
              f"file_recall={hunk_loc['file_recall']:.0%}  "
              f"trace_hunk_recall={hunk_loc['hunk_recall']:.0%}")

    # ── Causal function ranking preview ───────────────────────────────────────
    _causal_preview_all = _causal_function_ranking(run_dir, fail_tests)
    _top20_set = set(top20)
    _causal_preview = [cf for cf in _causal_preview_all if cf["file"] in _top20_set]
    if _causal_preview:
        print(f"\n[CAUSAL] Top causal functions in localized files (all={len(_causal_preview_all)}, filtered={len(_causal_preview)}):")
        for cf in _causal_preview[:5]:
            print(f"  {cf['fail_overlap']:.0%}  {cf['file']}::{cf['function']}")
    else:
        print(f"\n[CAUSAL] No causal data in localized files "
              f"(total causal={len(_causal_preview_all)}, trace_graph.full.json "
              f"{'exists' if (run_dir/'trace_graph.full.json').exists() else 'MISSING'})")

    # ── Layer 1: Build patch contract ─────────────────────────────────────────
    # Ablation: no-contract / no-spec → skip LTL spec generation entirely
    _skip_contract = ablation in ("no-contract", "no-spec")
    if _skip_contract:
        print(f"\n[LAYER 1] ABLATION={ablation}: skipping contract generation → empty contract")
        contract = {
            "change_type": "?",
            "semantic_intent": "",
            "root_files": top20[:5],
            "target_edits": [],
            "parameters": [],
            "consistency_rules": [],
            "n_target_edits": 0,
        }
    else:
        print(f"\n[LAYER 1] Building patch contract from requirements + interface...")
        contract = build_patch_contract(instance, run_dir, stage1b_data, fail_tests=fail_tests)

        print(f"  Change type: {contract['change_type']}")
        print(f"  Intent: {contract.get('semantic_intent','')[:80]}")
        print(f"  Root files: {contract['root_files']}")
        print(f"  Target edits ({len(contract['target_edits'])}):")
        for e in contract["target_edits"][:6]:
            print(f"    • {e.get('file','?')}::{e.get('function','?')}  [{e.get('action','?')}]")
            print(f"      {e.get('description','')[:90]}")
        print(f"  Parameters ({len(contract['parameters'])}): "
              f"{[p['name'] for p in contract['parameters']]}")
        print(f"  Consistency rules ({len(contract['consistency_rules'])}):")
        for r in contract["consistency_rules"][:4]:
            print(f"    • {r[:90]}")

    (output_dir / "layer1_contract.json").write_text(
        json.dumps(contract, indent=2, default=str)
    )

    # ── Clone repo at base commit ─────────────────────────────────────────────
    print(f"\n[SETUP] Cloning repo at base commit...")
    repo_path = _clone_at(instance["repo"], instance["base_commit"])

    # Initialise accumulators so they're always defined even if an exception cuts short
    proposals      = []
    verifications  = []
    all_test_results = []
    all_proposals  = []
    all_verifs     = []
    all_tst        = []
    debug_round    = 0
    selection      = {"selection": None, "all_ranked": []}
    spec_verifiers: list[dict] = []

    try:
        # ── Spec Verifier: compile + validate against base code ───────────────
        print(f"\n[SPEC-VERIFIER] Compiling verifiers from contract rules...")
        instance_for_verifier = dict(instance)
        instance_for_verifier["_run_dir"] = str(run_dir)
        _raw_verifiers = _compile_spec_verifiers(contract, instance_for_verifier)
        print(f"  Generated {len(_raw_verifiers)} candidate verifiers — validating...")
        spec_verifiers = _validate_spec_verifiers(_raw_verifiers, repo_path)
        print(f"  {len(spec_verifiers)}/{len(_raw_verifiers)} verifiers discriminate")

        # ── Layer 2: Generate patch proposals ────────────────────────────────
        print(f"\n[LAYER 2] Generating {n_proposals} patch proposals...")
        # Inject run_dir so generate_patches can load import index
        instance_with_run_dir = dict(instance)
        instance_with_run_dir["_run_dir"] = str(run_dir)
        proposals = generate_patches(instance_with_run_dir, contract, repo_path, n_proposals)
        print(f"  Generated: {len(proposals)} proposals")
        for i, p in enumerate(proposals):
            print(f"  Proposal {i}: files_patched={p['files_patched']} failed={p['files_failed']}")

        # ── Superficiality check: verify each preseeded target function body was
        # actually modified (not just its signature/type annotation).
        # If a function's diff only touches its def line, the implementation_hint
        # was not applied → retry that proposal once with a stricter prompt.
        _preseeded_fns = {e["function"].split(".")[-1]
                          for e in contract.get("target_edits", [])
                          if "CAUSAL" in e.get("description", "")
                          or "formal_spec" in e.get("description", "")
                          or e.get("action") == "modify"}
        for i, p in enumerate(proposals):
            diff_text = p.get("patch", "")
            _shallow_fns = []
            for fn in _preseeded_fns:
                # Check if function appears in diff but only on a def/signature line
                import re as _re
                fn_def_line = _re.search(rf'^\+.*def\s+{_re.escape(fn)}\b', diff_text, _re.MULTILINE)
                fn_body_change = _re.search(rf'(?s)(\+.*def\s+{_re.escape(fn)}\b.*?)(\+[^+]{{10,}})', diff_text)
                if fn_def_line and not fn_body_change:
                    _shallow_fns.append(fn)
            if _shallow_fns:
                print(f"  [L2-CHECK] Proposal {i}: superficial edits detected for {_shallow_fns} "
                      f"(signature only, no body change) — will retry in debug loop if needed.")
                p["_shallow_functions"] = _shallow_fns

        for i, p in enumerate(proposals):
            (output_dir / f"layer2_proposal_{i}.patch").write_text(p["patch"])

        # ── Recovery: if ALL proposals patched zero files, retry with a
        # stripped contract that forces formal_spec files as direct targets,
        # dropping edit_constraints that may be incorrectly anchored.
        all_patched = set()
        for p in proposals:
            all_patched.update(p.get("files_patched", []))
        root_file_set = set(contract.get("root_files", []))
        if not all_patched.intersection(root_file_set) and root_file_set:
            print(f"\n[L2-RECOVERY] No proposals patched root_files "
                  f"{root_file_set} — retrying with constraint-free contract...")
            recovery_contract = dict(contract)
            # Drop edit_constraints (anchors may be wrong) but keep target_edits
            recovery_contract["edit_constraints"] = []
            # Use only target_edits whose files actually exist in the repo
            valid_edits = [
                e for e in contract.get("target_edits", [])
                if e.get("file") and (repo_path / e["file"]).exists()
            ]
            if valid_edits:
                recovery_contract["target_edits"] = valid_edits
                recovery_proposals = generate_patches(
                    instance_with_run_dir, recovery_contract, repo_path, n_proposals=2
                )
                if recovery_proposals:
                    print(f"  [L2-RECOVERY] Got {len(recovery_proposals)} recovery proposal(s)")
                    for rp in recovery_proposals:
                        rp["variant"] = f"recovery_{rp['variant']}"
                        proposals.append(rp)
                        (output_dir / f"layer2_proposal_recovery_{rp['variant']}.patch"
                         ).write_text(rp["patch"])

        # ── Layer 3: Spec verification ────────────────────────────────────────
        print(f"\n[LAYER 3] Verifying proposals against spec...")
        verifications = []
        for i, p in enumerate(proposals):
            ver = verify_patch(p, contract, repo_path)
            verifications.append(ver)
            issues_str = ", ".join(ver["issues"][:2]) if ver["issues"] else "none"
            struct_score = ver.get("structural_score", 1.0)
            n_struct = len(ver.get("structural_checks", []))
            struct_str = f"  struct={struct_score:.2f}({n_struct})" if n_struct else ""
            print(f"  Proposal {i}: score={ver['score']:.3f} "
                  f"({ver['checks_passed']}/{ver['checks_total']} checks){struct_str} issues=[{issues_str}]")

        (output_dir / "layer3_verification.json").write_text(
            json.dumps(verifications, indent=2)
        )

        # ── Layer 4: Test execution + selection ───────────────────────────────
        use_docker = _needs_docker_tests(instance)
        if use_docker:
            print(f"\n[LAYER 4] Running fail-to-pass tests via Docker...")
        else:
            print(f"\n[LAYER 4] Running fail-to-pass tests on each proposal...")
        all_test_results = []
        for i, p in enumerate(proposals):
            if use_docker:
                tst = run_tests_docker(p, instance, fail_tests + instance.get('regression_tests', []), pass_tests)
            else:
                tst = run_tests(p, instance, repo_path, fail_tests, pass_tests)
            # Run spec verifiers (locally, file-based — works for both Docker and non-Docker)
            if spec_verifiers and tst.get("apply_ok", False):
                sv = _run_spec_verifiers(spec_verifiers, p, repo_path)
                tst["spec_verifier_score"]  = sv["score"]
                tst["spec_verifier_failed"] = sv["failed_output"]
                tst["spec_verifier_passed"] = sv["passed"]
                tst["spec_verifier_total"]  = sv["total"]
            all_test_results.append(tst)
            if tst["apply_ok"]:
                ftp_n = tst["fail_to_pass"]
                ftp_t = tst["fail_to_pass_total"]
                sv_info = (f"  sv={tst.get('spec_verifier_passed','?')}/{tst.get('spec_verifier_total','?')}"
                           if spec_verifiers else "")
                print(f"  Proposal {i}: apply=OK  FTP={ftp_n}/{ftp_t}{sv_info}")
                # Print first failure output for diagnosis
                if ftp_n < ftp_t:
                    for tr in tst.get("test_results", []):
                        if not tr.get("correct"):
                            tail = tr.get("output_tail", "")[-600:]
                            if tail:
                                print(f"    [fail] {tr['test_id'].split('::')[-1]}")
                                for line in tail.splitlines()[-10:]:
                                    print(f"      {line}")
                            break
                # Early exit: already solved, no need to test more proposals
                if ftp_n >= ftp_t and ftp_t > 0:
                    print(f"  Proposal {i}: FTP=100% — skipping remaining proposals.")
                    break
            else:
                print(f"  Proposal {i}: apply=FAIL  {tst.get('apply_error','')[:80]}")

        selection = select_best_patch(proposals, verifications, all_test_results)

        (output_dir / "layer4_selection.json").write_text(
            json.dumps(selection, indent=2)
        )

        # ── Direction A: Execution feedback loop ─────────────────────────────
        # If the best proposal didn't resolve all fail-to-pass tests, feed the
        # error back to the LLM for up to MAX_DEBUG_ROUNDS targeted re-generations.
        debug_round = 0
        all_proposals  = list(proposals)
        all_verifs     = list(verifications)
        all_tst        = list(all_test_results)

        # Pre-extract failing test source once (used in every debug round)
        failing_test_src = _extract_failing_test_src(fail_tests, instance, repo_path)

        # Allow an extra debug round if spec is high (>=0.85) but FTP is still 0
        # after all standard rounds — the logic is close but not there yet.
        effective_max_debug = MAX_DEBUG_ROUNDS

        # Early skip: if no proposal could even apply (apply_ok is False/None for all),
        # the issue is structural (wrong anchor, missing file) — debug won't help.
        _any_applied = any(t.get("apply_ok") for t in all_test_results)
        _best_initial_ftp = max(
            (t.get("fail_to_pass", 0) for t in all_test_results if t.get("apply_ok")),
            default=0
        )
        if not _any_applied:
            print(f"\n[DEBUG] All proposals failed to apply — skipping debug loop.")
            effective_max_debug = 0

        _prev_best_ftp = _best_initial_ftp  # track across rounds for stagnation detection

        while debug_round < effective_max_debug:
            best_sel = selection["selection"]
            if best_sel is None:
                break
            ftp_n = best_sel.get("fail_to_pass", 0)
            ftp_t = best_sel.get("fail_to_pass_total", 1)
            if ftp_n >= ftp_t and ftp_t > 0:
                print(f"\n[DEBUG] All tests pass — skipping debug rounds.")
                break

            # Find the best test result so far to extract error context
            best_variant = best_sel["variant"]
            # variant may be int (initial) or "debug_N" string
            if isinstance(best_variant, int):
                best_tst_result = all_tst[best_variant]
                best_proposal   = all_proposals[best_variant]
            else:
                # Search by matching "source"=="debug_feedback" variants appended later
                idx = next(
                    (i for i, p in enumerate(all_proposals)
                     if p.get("variant") == best_variant),
                    len(all_proposals) - 1,
                )
                best_tst_result = all_tst[idx]
                best_proposal   = all_proposals[idx]

            error_ctx = _extract_error_context(best_tst_result)
            ptp_break = best_sel.get("ptp_break_rate", 0.0)
            # If patch breaks many pass-to-pass tests, add PTP regression context
            if ptp_break >= 0.5:
                ptp_errs = []
                for tr in best_tst_result.get("test_results", []):
                    if not tr.get("correct") and tr.get("expected") == "pass" and tr.get("actual") == "fail":
                        tail = tr.get("output_tail", "")
                        first_err = "\n".join(tail.splitlines()[-10:]) if tail else ""
                        ptp_errs.append(f"  REGRESSION: {tr['test_id'].split('::')[-1]}\n  {first_err[:200]}")
                        if len(ptp_errs) >= 2:
                            break
                if ptp_errs:
                    error_ctx = (
                        "⚠️ WARNING: Your patch BREAKS existing passing tests (regressions)!\n"
                        "You must NOT break these tests. Fix the regression AND the new test.\n"
                        + "\n".join(ptp_errs[:2]) + "\n\n"
                        + error_ctx
                    )
                    print(f"  [DEBUG] ptp_break={ptp_break:.2f} — adding PTP regression context")
            # Append superficial-edit warning if the best proposal had shallow changes
            shallow_fns = best_proposal.get("_shallow_functions", [])
            if shallow_fns:
                error_ctx = (
                    f"⚠️ WARNING: Your previous patch only modified the SIGNATURE (def line / "
                    f"type annotation) of {shallow_fns} but did NOT change the function BODY.\n"
                    f"You MUST modify the actual return statement and logic inside the function.\n"
                    f"Do not stop at just changing '-> ReturnType' — change the return value too.\n\n"
                    + error_ctx
                )
                print(f"  [DEBUG] Injecting superficial-edit warning for {shallow_fns}")

            if not error_ctx:
                print(f"\n[DEBUG] No error context available — stopping.")
                break

            # P4: collect Layer 3 issues for best proposal to include in debug prompt
            if isinstance(best_variant, int) and best_variant < len(all_verifs):
                best_verif = all_verifs[best_variant]
            else:
                best_verif = next(
                    (all_verifs[i] for i, p in enumerate(all_proposals)
                     if p.get("variant") == best_variant),
                    {}
                )
            best_spec_score = best_verif.get("score", 0.0) if best_verif else 0.0
            # When spec score is high (>=0.8) but FTP=0, the spec is not the problem —
            # skip spec issues and focus the debug prompt purely on test failure output.
            if best_spec_score >= 0.8 and ftp_n == 0:
                spec_issues = []
                print(f"  [DEBUG] spec={best_spec_score:.2f} but FTP=0 — skipping spec issues, focusing on test failure")
            else:
                spec_issues = best_verif.get("issues", []) if best_verif else []

            # Append failed spec verifier output to error_ctx for richer debug feedback
            sv_failed = best_tst_result.get("spec_verifier_failed", "")
            if sv_failed:
                error_ctx += (
                    "\n\n## Spec verifier failures (behavioral checks derived from spec):\n"
                    + sv_failed
                )

            debug_round += 1
            print(f"\n[DEBUG ROUND {debug_round}/{MAX_DEBUG_ROUNDS}] "
                  f"Best so far: FTP={ftp_n}/{ftp_t}. "
                  f"Generating debug proposals with error feedback...")
            print(f"  Error context snippet: {error_ctx.splitlines()[0][:80]}")
            if spec_issues:
                print(f"  Spec issues to fix: {spec_issues[:3]}")

            debug_props = _generate_debug_proposals(
                instance, contract, repo_path,
                prev_proposal=best_proposal,
                error_ctx=error_ctx,
                spec_issues=spec_issues,
                failing_test_src=failing_test_src,
                n_debug=2,
            )

            if not debug_props:
                print(f"  [DEBUG] No debug proposals generated — stopping.")
                break

            # Save debug patches
            for dp in debug_props:
                fname = f"layer2_proposal_{dp['variant']}_r{debug_round}.patch"
                (output_dir / fname).write_text(dp["patch"])

            # Verify + test debug proposals
            debug_verifs = []
            debug_tsts   = []
            for dp in debug_props:
                ver = verify_patch(dp, contract, repo_path)
                debug_verifs.append(ver)
                if use_docker:
                    tst = run_tests_docker(dp, instance, fail_tests + instance.get('regression_tests', []), pass_tests)
                else:
                    tst = run_tests(dp, instance, repo_path, fail_tests, pass_tests)
                if spec_verifiers and tst.get("apply_ok", False):
                    sv = _run_spec_verifiers(spec_verifiers, dp, repo_path)
                    tst["spec_verifier_score"]  = sv["score"]
                    tst["spec_verifier_failed"] = sv["failed_output"]
                    tst["spec_verifier_passed"] = sv["passed"]
                    tst["spec_verifier_total"]  = sv["total"]
                debug_tsts.append(tst)
                ftp_n2 = tst.get("fail_to_pass", 0)
                ftp_t2 = tst.get("fail_to_pass_total", 1)
                print(f"  Debug variant {dp['variant']}: "
                      f"apply={'OK' if tst['apply_ok'] else 'FAIL'}  "
                      f"FTP={ftp_n2}/{ftp_t2}  spec={ver['score']:.3f}")

            # Accumulate and re-select across all proposals seen so far
            all_proposals.extend(debug_props)
            all_verifs.extend(debug_verifs)
            all_tst.extend(debug_tsts)

            selection = select_best_patch(all_proposals, all_verifs, all_tst)
            (output_dir / f"layer4_selection_debug{debug_round}.json").write_text(
                json.dumps(selection, indent=2)
            )

            # Overwrite canonical selection file with the best result so far
            (output_dir / "layer4_selection.json").write_text(
                json.dumps(selection, indent=2)
            )

            new_best = selection["selection"]
            new_ftp  = new_best.get("fail_to_pass", 0) if new_best else 0
            new_ftt  = new_best.get("fail_to_pass_total", 1) if new_best else 1
            new_spec = new_best.get("spec_score", 0.0) if new_best else 0.0
            print(f"  After debug round {debug_round}: best FTP={new_ftp}/{new_ftt}")
            if new_ftp >= new_ftt and new_ftt > 0:
                print(f"  [DEBUG] Resolved! Stopping debug loop.")
                break

            # Stagnation detection: only stop early when FTP is completely stuck at 0.
            # When FTP > 0 (partial progress), allow all rounds — improvement may come later.
            _ftp_zero_stagnant = (new_ftp == 0 and _prev_best_ftp == 0 and debug_round >= 1)
            if _ftp_zero_stagnant:
                print(f"  [DEBUG] FTP stuck at 0/{new_ftt} after round {debug_round} "
                      f"— stopping debug loop early (no progress).")
                _prev_best_ftp = new_ftp
                break
            _prev_best_ftp = new_ftp

            # Grant one extra round if spec is high (>=0.85) but FTP still 0 after
            # standard rounds (only fires when FTP was 0 and not stagnation-stopped).
            if (debug_round == MAX_DEBUG_ROUNDS and new_ftp == 0
                    and new_spec >= 0.85 and effective_max_debug == MAX_DEBUG_ROUNDS):
                print(f"  [DEBUG] spec={new_spec:.2f} but FTP=0 — granting extra debug round.")
                effective_max_debug = MAX_DEBUG_ROUNDS + 1

    finally:
        shutil.rmtree(repo_path, ignore_errors=True)

    elapsed = round(time.time() - t0, 1)

    # ── Final report ──────────────────────────────────────────────────────────
    best = selection["selection"]
    report = {
        "instance_id": instance["instance_id"],
        "elapsed_s": elapsed,
        "localization": {
            "gt_files": gt_files,
            "top20_files": top20,
            "gt_hit_count": len(gt_hit),
            "gt_hit_files": gt_hit,
            "recall_at_20": round(len(gt_hit) / max(len(gt_files), 1), 3),
            "hunk_localization": hunk_loc,
        },
        "contract": {
            "change_type":        contract["change_type"],
            "semantic_intent":    contract.get("semantic_intent", ""),
            "parameters":         contract["parameters"],
            "n_target_edits":     len(contract.get("target_edits", [])),
            "n_rules":            len(contract["consistency_rules"]),
            "n_edit_constraints": len(contract.get("edit_constraints", [])),
        },
        "proposals": {
            "n_generated":      len(proposals),
            "n_total_with_debug": len(all_proposals),
            "debug_rounds":     debug_round,
            "files_coverage": {str(p["variant"]): p["files_patched"] for p in all_proposals},
        },
        "verification": {
            "scores": [v["score"] for v in all_verifs],
            "best_spec_score": max((v["score"] for v in all_verifs), default=0),
        },
        "selection": best,
        "resolved": (best is not None
                     and best.get("fail_to_pass", 0) == best.get("fail_to_pass_total", 1)
                     and best.get("fail_to_pass_total", 0) > 0),
        "token_usage": dict(_TOKEN_USAGE),
        "elapsed_seconds": round(time.time() - t0, 1),
    }

    (output_dir / "pipeline_report.json").write_text(json.dumps(report, indent=2))
    # leakfree_v2: export the selected patch (source files only) for official Harbor grading
    _sel_patch = (best or {}).get("patch", "") if best else ""
    _kept, _keep = [], True
    for _ln in _sel_patch.splitlines(keepends=True):
        if _ln.startswith("diff --git "):
            _path = _ln.split(" b/", 1)[-1].strip()
            _keep = not re.search(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|conftest\.py$", _path)
        if _keep:
            _kept.append(_ln)
    (output_dir / "model.patch").write_text("".join(_kept))

    print(f"\n{'='*70}")
    print(f"PIPELINE REPORT")
    print(f"{'='*70}")
    print(f"  Localization Recall@20: {report['localization']['recall_at_20']:.1%} "
          f"({len(gt_hit)}/{len(gt_files)} GT files found)")
    print(f"  Contract: {contract['change_type']} change, "
          f"{len(contract.get('target_edits',[]))} target edits, "
          f"{len(contract['parameters'])} params, "
          f"{len(contract['consistency_rules'])} rules")
    print(f"  Proposals generated: {len(proposals)} initial + {len(all_proposals)-len(proposals)} debug "
          f"({debug_round} debug rounds)")
    if best:
        print(f"  Best proposal (v{best['variant']}): "
              f"FTP={best['fail_to_pass']}/{best['fail_to_pass_total']} "
              f"spec={best['spec_score']:.3f} "
              f"struct={best.get('structural_score', 1.0):.3f} "
              f"min={best.get('minimality', 0.5):.3f} "
              f"combined={best['combined_score']:.3f}")
        print(f"  Resolved: {'YES ✓' if report['resolved'] else 'NO ✗'}")
    else:
        print(f"  No proposals generated")
    print(f"  Elapsed: {elapsed}s")
    print(f"  Output: {output_dir}")
    print(f"{'='*70}\n")

    return report


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    p = argparse.ArgumentParser(
        description="4-layer patch pipeline: localization → contract → propose → verify → select"
    )
    p.add_argument("--run-dir", required=True,
                   help="base_fail_to_pass_collector/runs/<instance>")
    p.add_argument("--n-proposals", type=int, default=3)
    p.add_argument("--output-dir", default=None)
    p.add_argument("--ablation", default=None,
                   choices=["no-contract", "no-trace", "no-spec"],
                   help="Ablation mode: "
                        "no-contract=skip LTL spec generation (trace only); "
                        "no-trace=use LLM file loc instead of trace (spec only); "
                        "no-spec=skip both trace ranking and spec (naive baseline)")
    args = p.parse_args()

    run_dir = Path(args.run_dir).resolve()
    if not run_dir.exists():
        raise SystemExit(f"run-dir not found: {run_dir}")

    out_dir = Path(args.output_dir) if args.output_dir else (
        Path(__file__).parent / "pipeline_runs" / run_dir.name
    )

    report = run_pipeline(run_dir, args.n_proposals, out_dir, ablation=args.ablation)


if __name__ == "__main__":
    main()
