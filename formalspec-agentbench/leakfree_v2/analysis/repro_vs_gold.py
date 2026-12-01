"""EVALUATION-ONLY (never imported by repair code): do the generated reproduction tests pass
with the gold patch? Measures test validity (RQ5). Reads solution/gold_patch.diff."""
import json, re, subprocess, sys, tempfile
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from v2_task import TEST_ENV
from gen_repro import _node_id
from pathlib import Path
V2 = Path("/ARTIFACT/SWE-bench_Pro-os/v2/tasks")

def check(run_dir: Path) -> dict:
    iid = run_dir.name
    repro = json.loads((run_dir / "repro" / "repro.json").read_text())
    image = re.search(r"^FROM\s+(\S+)", (V2 / iid / "environment" / "Dockerfile").read_text(), re.M).group(1)
    tmp = Path(tempfile.mkdtemp(prefix="gold_"))
    (tmp / "gold.patch").write_text((V2 / iid / "solution" / "gold_patch.diff").read_text())
    (tmp / "repro.patch").write_text((run_dir / "repro.patch").read_text())
    tp = repro["test_path"]
    inst = json.loads((run_dir / "instance.json").read_text())
    exports = "".join(f"export {k}={__import__('shlex').quote(str(v))}\n" for k, v in TEST_ENV.get(inst["repo"], {}).items())
    (tmp / "run.sh").write_text(f"""{exports}cd /app 2>/dev/null || cd /testbed
git apply /x/gold.patch && git apply /x/repro.patch || echo APPLY_FAIL
python3 -m pytest -p no:cacheprovider -q --junitxml=/x/junit.xml {tp} >/dev/null 2>&1; chmod a+rw /x/junit.xml
""")
    subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
                    image, "bash", "/x/run.sh"], capture_output=True, text=True, timeout=600)
    import xml.etree.ElementTree as ET
    res = {}
    if (tmp / "junit.xml").exists():
        for tc in ET.parse(tmp / "junit.xml").iter("testcase"):
            bad = tc.find("failure") is not None or tc.find("error") is not None
            res[_node_id(tp, tc.get("classname") or "", tc.get("name"))] = "FAIL" if bad else "PASS"
    kept = repro["fail_on_base"]
    return {"instance_id": iid, "kept": len(kept),
            "kept_pass_with_gold": sum(res.get(n) == "PASS" for n in kept),
            "per_test": {n: res.get(n, "MISSING") for n in kept}}

if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(json.dumps(check(Path(d))))
