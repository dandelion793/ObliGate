"""EVALUATION-ONLY: do leak-free generated tests discriminate correct from incorrect patches?

For each task, apply a patch (e.g. a baseline agent's model.patch) plus our reproduction test
file, run the kept reproduction tests and the regression set inside the task image, and report
the pass counts next to the official verdict.
Usage: python3 verifier_signal.py <experiment dir> <harbor job dir with instance_*/agent/model.patch>
"""
import glob, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from v2_task import TEST_ENV
from structured_runner import run_nodes

V2 = Path("/ARTIFACT/SWE-bench_Pro-os/v2/tasks")


def run(exp: Path, job: Path) -> list[dict]:
    rows = []
    for rj in sorted(glob.glob(str(job / "instance_*" / "result.json"))):
        r = json.load(open(rj))
        iid = r["task_name"].split("/")[-1]
        official = ((r.get("verifier_result") or {}).get("rewards") or {}).get("reward")
        patch = Path(rj).parent / "agent" / "model.patch"
        rd = exp / "runs" / iid
        repro = json.loads((rd / "repro" / "repro.json").read_text())
        inst = json.loads((rd / "instance.json").read_text())
        tests = repro["fail_on_base"] + repro.get("regression_tests", [])
        img = re.search(r"^FROM\s+(\S+)", (V2 / iid / "environment" / "Dockerfile").read_text(), re.M).group(1)
        result = run_nodes(image=img, repo=inst["repo"], base_commit=inst["base_commit"],
                           env=TEST_ENV.get(inst["repo"], {}),
                           repro_patch=(rd / "repro.patch").read_text(),
                           candidate_patch=patch.read_text() if patch.exists() else "", nodes=tests)
        nodes = result["nodes"]
        usable = result["suite_status"] == "OK"
        rows.append({"instance_id": iid, "official": official,
                     "suite_status": result["suite_status"], "nodes": nodes,
                     "apply_fail": result["suite_status"] in {"PATCH_APPLY_FAIL", "REPRO_PATCH_APPLY_FAIL"},
                     # Retained for legacy report readers; abstentions have no scored totals.
                     "repro_pass": sum(nodes.get(t, {}).get("status") == "PASS" for t in repro["fail_on_base"]) if usable else None,
                     "repro_total": len(repro["fail_on_base"]) if usable else None,
                     "regr_pass": sum(nodes.get(t, {}).get("status") == "PASS" for t in repro.get("regression_tests", [])) if usable else None,
                     "regr_total": len(repro.get("regression_tests", [])) if usable else None})
        print(json.dumps(rows[-1]), flush=True)
    return rows


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
