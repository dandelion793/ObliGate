"""M4 comparator: Agentless-style reproduction tests.

Follows Agentless (OpenAutoCoder/Agentless @ 5ce5888):
  - agentless/test/generate_reproduction_tests.py: prompt (verbatim), one greedy sample plus
    temperature-0.8 samples, keep tests that print "Issue reproduced" on the original code,
    normalize, and majority-vote to a single test (ties go to the first appearance);
  - agentless/repair/rerank.py: patch selection rule (implemented in m4/eval.py).
The {problem_statement} slot receives the same task text ObliGate gets (problem statement +
requirements + new interfaces), so both generators see equal information.
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import run_pipeline as rp

PROMPT = '''
We are currently solving the following issue within our repository. Here is the issue text:
--- BEGIN ISSUE ---
{problem_statement}
--- END ISSUE ---

Please generate a complete test that can be used to reproduce the issue.

The complete test should contain the following:
1. Necessary imports
2. Code to reproduce the issue described in the issue text
3. Print "Issue reproduced" if the outcome indicates that the issue is reproduced
4. Print "Issue resolved" if the outcome indicates that the issue has been successfully resolved
5. Print "Other issues" if the outcome indicates there are other issues with the source code

Here is an example:

```python
from sqlfluff import lint

def test__rules__std_L060_raised() -> None:
    try:
        sql = "SELECT   IFNULL(NULL, 100),
            NVL(NULL,100);"
        result = lint(sql, rules=["L060"])
        assert len(result) == 2
    except:
        print("Other issues")
        return

    try:
        assert result[0]["description"] == "Use 'COALESCE' instead of 'IFNULL'."
        assert result[1]["description"] == "Use 'COALESCE' instead of 'NVL'."
        print("Issue resolved")
    except AssertionError:
        print("Issue reproduced")
        return

    return

test__rules__std_L060_raised()
```

Please ensure the generated test reflects the issue described in the provided issue text.
The generated test should be able to be used to both reproduce the issue as well as to verify the issue has been fixed.
Wrap the complete test in ```python...```.
'''


def _first_code_block(text: str) -> str:
    m = re.search(r"```python\s*(.*?)```", text, re.S) or re.search(r"```\s*(.*?)```", text, re.S)
    return (m.group(1) if m else "").strip()


def normalize(code: str) -> str:
    """Agentless-style normalization: drop docstrings and comments, canonical formatting."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code.strip()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant) \
                    and isinstance(first.value.value, str):
                node.body = node.body[1:] or [ast.Pass()]
    return ast.unparse(tree)


def run_scripts(inst: dict, scripts: list[str], candidate_patch: str = "", timeout_s: int = 1800) -> list[str]:
    """Run each script from the repo root in one container; return per-script outcome:
    REPRODUCED / RESOLVED / OTHER / NO_OUTPUT. Candidate patch is optional."""
    tmp = Path(tempfile.mkdtemp(prefix="agentless_"))
    for i, s in enumerate(scripts):
        (tmp / f"s{i}.py").write_text(s)
    (tmp / "candidate.patch").write_text(candidate_patch)
    import shlex
    exports = "".join(f"export {k}={shlex.quote(str(v))}\n" for k, v in inst.get("test_env", {}).items())
    xvfb = "Xvfb :99 -screen 0 1024x768x24 &>/dev/null & sleep 1; export DISPLAY=:99\n" \
        if "qutebrowser" in inst["instance_id"] else ""
    (tmp / "run.sh").write_text(f"""{exports}{xvfb}cd /app 2>/dev/null || cd /testbed
git reset -q --hard {inst['base_commit']} && git clean -fdq
if [ -s /x/candidate.patch ]; then git apply /x/candidate.patch 2>/dev/null || git apply --3way /x/candidate.patch 2>/dev/null || echo APPLY_FAIL > /x/apply_fail; fi
for i in $(seq 0 {len(scripts) - 1}); do cp /x/s$i.py ./reproduce_bug_$i.py; timeout 120 python3 reproduce_bug_$i.py > /x/out_$i.txt 2>&1; rm -f reproduce_bug_$i.py; done
chmod -R a+rw /x
""")
    try:
        subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
                        inst["docker_image"], "bash", "/x/run.sh"], capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return ["TIMEOUT"] * len(scripts)
    if (tmp / "apply_fail").exists():
        return ["APPLY_FAIL"] * len(scripts)
    res = []
    for i in range(len(scripts)):
        out = (tmp / f"out_{i}.txt").read_text(errors="replace") if (tmp / f"out_{i}.txt").exists() else ""
        res.append("RESOLVED" if "Issue resolved" in out else "REPRODUCED" if "Issue reproduced" in out
                   else "OTHER" if out.strip() else "NO_OUTPUT")
    return res


def generate(inst: dict, task_text: str, out_dir: Path, n_samples: int = 40, workers: int = 8) -> dict:
    """Sample n tests (0: greedy, rest: T=0.8), verify on base, majority-vote for prefixes 8 and 40."""
    out_dir.mkdir(parents=True, exist_ok=True)
    msg = PROMPT.format(problem_statement=task_text).strip()
    rp._reset_token_usage()

    def sample(i):
        return _first_code_block(rp._call_llm([{"role": "user", "content": msg}],
                                              temperature=0.0 if i == 0 else 0.8, max_tokens=2048))
    with ThreadPoolExecutor(workers) as ex:
        codes = list(ex.map(sample, range(n_samples)))
    tokens = dict(rp._TOKEN_USAGE)
    base = run_scripts(inst, [c or "pass" for c in codes])
    verified = [bool(c) and b == "REPRODUCED" for c, b in zip(codes, base)]

    def vote(prefix: int):
        cnt, first = Counter(), {}
        for i in range(prefix):
            if verified[i]:
                k = normalize(codes[i]); cnt[k] += 1; first.setdefault(k, i)
        if not cnt:
            return None
        top = max(cnt.values())
        return min(first[k] for k, v in cnt.items() if v == top)
    rec = {"n_samples": n_samples, "tokens": tokens, "base_outcomes": base, "verified": verified,
           "selected_index": {"A2_n40": vote(n_samples), "A3_n8": vote(min(8, n_samples))}}
    (out_dir / "samples.json").write_text(json.dumps(codes, indent=1))
    (out_dir / "agentless.json").write_text(json.dumps(rec, indent=2))
    return {**rec, "codes": codes}
