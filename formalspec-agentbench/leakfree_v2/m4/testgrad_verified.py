"""Run the TestGRAD reimplementation unchanged on SWE-bench Verified (plan: formalspec-paper/experiments/m6_testgrad_pro/PLAN.md).

Only the test execution differs from Pro: each repository's official SWE-bench test command runs the touched test files
(Django's runtests.py and SymPy's bin/test have no pytest), and the official log parser gives per-test status.
Usage: python3 m4/testgrad_verified.py <run dir> <task list json> <out dir> --cap-usd X [--parallel 3]
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402

verified_task.install()
import testgrad as tg  # noqa: E402
from driver import DATA_DISK  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402
from swebench.harness.constants import MAP_REPO_VERSION_TO_SPECS  # noqa: E402
from swebench.harness.log_parsers import MAP_REPO_TO_PARSER  # noqa: E402
from swebench.harness.test_spec.python import get_test_directives  # noqa: E402

PYTEST_REPOS = {"astropy/astropy", "psf/requests", "matplotlib/matplotlib", "pylint-dev/pylint", "pydata/xarray",
                "pytest-dev/pytest", "scikit-learn/scikit-learn", "mwaskom/seaborn"}
STATUS = {"PASSED": "PASS", "XFAIL": "PASS", "FAILED": "FAIL", "ERROR": "FAIL", "SKIPPED": "SKIP", "XPASS": "PASS"}

tg.SYSTEM = (tg.SYSTEM
             .replace("Only files named test_*.py under", "Only files named test_*.py or tests.py under")
             .replace("Tests run inside the project's\nenvironment with pytest, without network.",
                      "Tests run inside the project's\nenvironment with its own runner (Django: tests/runtests.py, which collects only unittest TestCase classes; "
                      "SymPy: bin/test; others: pytest), without network."))


def testfile(path: str) -> bool:
    name, parts = Path(path).name, Path(path).parts
    return path.endswith(".py") and (name.startswith("test_") or name == "tests.py") and \
        bool({"test", "tests", "testing"} & set(parts[:-1]))


def node_key(key: str, suite: dict) -> str:
    """Map a parser key to file::Class::name where the touched files allow it, so the checker can show the source."""
    if "::" in key and key.split("::")[0] in suite:
        return key
    m = re.match(r"(\w+) \(([\w.]+)\)", key)  # Django: "test_x (app.tests.Class)" or "(app.tests.Class.test_x)"
    if m:
        name, dotted = m.group(1), m.group(2)
        for p in sorted(suite, key=len, reverse=True):
            mod = (p[len("tests/"):] if p.startswith("tests/") else p)[:-3].replace("/", ".")
            if dotted.startswith(mod + "."):
                rest = [x for x in dotted[len(mod) + 1:].split(".") if x != name]
                return "::".join([p, *rest, name])
        return key
    m = re.match(r"(test\w*)", key)  # SymPy: bare function name
    if m:
        hits = [p for p, c in suite.items() if re.search(rf"^\s*def {m.group(1)}\(", c, re.M)]
        if len(hits) == 1:
            return f"{hits[0]}::{m.group(1)}"
    return key


def run_chunk(inst: dict, patches: dict[str, str], suite: dict, deleted: set, timeout_s: int = 3600) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="m6tgv_", dir=Path(DATA_DISK) / "anon" / ".m6tg_tmp"))
    try:
        names = list(patches)
        for i, n in enumerate(names):
            (tmp / f"p{i}.patch").write_text(strip_binary_hunks(patches[n])[0])
        for p, content in suite.items():
            f = tmp / "suite" / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(content)
        specs = MAP_REPO_VERSION_TO_SPECS[inst["repo"]][inst["version"]]
        fake = "".join(f"diff --git a/{p} b/{p}\n" for p in sorted(suite))
        directives = get_test_directives({"repo": inst["repo"], "test_patch": fake})
        desel = " ".join(f"--deselect '{n}'" for n in sorted(deleted) if "'" not in n) if inst["repo"] in PYTEST_REPOS else ""
        env = "\n".join(specs.get("eval_commands", []))
        pp = "export PYTHONPATH=/testbed\n"  # some images install the package non-editable (old Django eggs, requests)
        (tmp / "run.sh").write_text(f"""set +e
source /opt/miniconda3/bin/activate; conda activate testbed
cd /testbed
{env}
{pp}git config --global --add safe.directory /testbed
for i in $(seq 0 {len(names) - 1}); do
  git reset -q --hard {inst['base_commit']} && git clean -fdq
  if [ -s /x/p$i.patch ]; then git apply /x/p$i.patch 2>/dev/null || git apply --3way /x/p$i.patch 2>/dev/null || patch --batch --fuzz=3 -p1 -i /x/p$i.patch >/dev/null 2>&1 || {{ echo APPLY_CANDIDATE_FAIL > /x/out_$i.txt; continue; }}; fi
  cp -r /x/suite/. ./
  timeout 900 env {specs['test_cmd']} {desel} {' '.join(directives)} > /x/out_$i.txt 2>&1 < /dev/null
  echo "rc=$?" >> /x/out_$i.txt
done
chmod -R a+rw /x
""")
        try:
            subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
                            inst["docker_image"], "bash", "/x/run.sh"], capture_output=True, text=True, timeout=timeout_s)
        except subprocess.TimeoutExpired:
            pass
        parse = MAP_REPO_TO_PARSER[inst["repo"]]
        res = {}
        for i, n in enumerate(names):
            f = tmp / f"out_{i}.txt"
            raw = f.read_text(errors="replace") if f.exists() else ""
            if raw.startswith("APPLY_CANDIDATE_FAIL"):
                res[n] = {"status": "APPLY_FAIL"}
            elif "rc=" not in raw or "rc=124" in raw:
                res[n] = {"status": "TIMEOUT"}
            else:
                parsed = parse(raw, None)
                nodes = {}
                for k, v in parsed.items():
                    st = STATUS.get(str(v).upper(), "FAIL")
                    nodes[node_key(k, suite)] = (st, "" if st == "PASS" else failure_text(raw, k))
                half = tg.TRACE_CHARS // 2  # runners print the collection summary first and errors last
                res[n] = {"status": "OK", "nodes": nodes, "tail": "" if nodes else raw[:half] + "\n...\n" + raw[-half:]}
        return res
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def failure_text(raw: str, key: str) -> str:
    """The log text after the first mention of the test, as the failure message (parsers return status only)."""
    name = re.match(r"[\w/.:\[\]-]+", key.split(" ")[0])
    i = raw.find(name.group(0)) if name else -1
    j = raw.find("Traceback", i if i >= 0 else 0)
    return raw[j:j + tg.TRACE_CHARS] if j >= 0 else raw[-tg.TRACE_CHARS:]


tg.testfile = testfile
tg.run_chunk = run_chunk

if __name__ == "__main__":
    sys.argv = [str(HERE / "testgrad.py")] + sys.argv[1:]
    tg.main()
