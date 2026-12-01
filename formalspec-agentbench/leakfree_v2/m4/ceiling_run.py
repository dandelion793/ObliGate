"""Ceiling analysis, step 1: replay hidden tests on sampled incorrect patches (plan: experiments/m4_ceiling/PLAN.md).

DIAGNOSTIC ONLY. This module reads hidden fields (test_patch, fail_to_pass, pass_to_pass) and is imported by no selector.
Usage: python3 m4/ceiling_run.py <m4 dir> <task list json> <out dir> [--per-repo 10] [--max-tries 16] [--workers 4]
Output: <out dir>/replay.jsonl
"""
from __future__ import annotations

import argparse
import ast
import json
import random
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import v1_task  # noqa: E402
from driver import DATA_DISK, sample_candidates  # noqa: E402
from failure_eval import repo  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402

SCRIPTS = Path("/ARTIFACT/SWE-bench_Pro-os/run_scripts")
REPOS = ("ansible", "openlibrary", "qutebrowser")


def listed(x):
    if not isinstance(x, str):
        return list(x or [])
    try:
        return json.loads(x)
    except ValueError:
        return ast.literal_eval(x)


def replay(row, inst, patch, tmp_root):
    tmp = Path(tempfile.mkdtemp(prefix="m4ceil_", dir=tmp_root))
    try:
        patch, _ = strip_binary_hunks(patch)
        (tmp / "candidate.patch").write_text(patch)
        d = SCRIPTS / row["instance_id"]
        shutil.copy(d / "run_script.sh", tmp); shutil.copy(d / "parser.py", tmp)
        files = ",".join(listed(row["selected_test_files_to_run"]))
        checkout = row["before_repo_set_cmd"].strip().split("\n")[-1]
        (tmp / "run.sh").write_text(f"""set +e
cd /app 2>/dev/null || cd /testbed || exit 97
git reset -q --hard {row['base_commit']} && git clean -fdq
git apply /x/candidate.patch 2>/dev/null || git apply --3way /x/candidate.patch 2>/dev/null || patch --batch --fuzz=3 -p1 -i /x/candidate.patch >/dev/null 2>&1 || {{ echo APPLY_CANDIDATE_FAIL; exit 95; }}
{checkout}
bash /x/run_script.sh {files} > /x/stdout.log 2> /x/stderr.log
python3 /x/parser.py /x/stdout.log /x/stderr.log /x/output.json
chmod -R a+rw /x
""")
        try:
            p = subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", "-v", f"{tmp}:/x",
                                inst["docker_image"], "bash", "/x/run.sh"], capture_output=True, text=True, timeout=1800)
        except subprocess.TimeoutExpired:
            return {"status": "TIMEOUT"}
        if "APPLY_CANDIDATE_FAIL" in p.stdout + p.stderr:
            return {"status": "APPLY_FAIL"}
        if not (tmp / "output.json").exists():
            return {"status": "NO_OUTPUT", "tail": p.stderr[-300:]}
        res = {t["name"]: t["status"] for t in json.loads((tmp / "output.json").read_text())["tests"]}
        f2p, p2p = listed(row["fail_to_pass"]), listed(row["pass_to_pass"])
        bad = [t for t in f2p + p2p if res.get(t) != "PASSED"]
        out = (tmp / "stdout.log").read_text(errors="replace")
        return {"status": "OK", "failed": bad[:30], "n_failed": len(bad), "n_f2p_failed": sum(t in f2p for t in bad),
                "n_expected": len(f2p) + len(p2p), "stdout_tail": out[-12000:]}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("m4"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--per-repo", type=int, default=10); ap.add_argument("--max-tries", type=int, default=16)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    run, out = Path(a.m4) / "run", Path(a.out)
    from datasets import load_dataset
    ds = load_dataset("ScaleAI/SWE-bench_Pro", "v1", split="test")
    keep = ("instance_id", "base_commit", "patch", "test_patch", "fail_to_pass", "pass_to_pass", "before_repo_set_cmd", "selected_test_files_to_run")
    rows = {r["instance_id"]: {k: r[k] for k in keep} for r in ds.select_columns(list(keep))}
    tasks = json.loads(Path(a.tasks).read_text())
    local = set(subprocess.run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"], capture_output=True, text=True).stdout.split())
    tmp_root = Path(DATA_DISK) / "anon" / ".m4ceil_tmp"; tmp_root.mkdir(exist_ok=True)
    f = out / "replay.jsonl"
    done = [json.loads(l) for l in f.open()] if f.exists() else []
    for r in REPOS:
        ts = sorted(t for t in tasks if repo(t) == r)
        random.Random(f"ceiling-{r}").shuffle(ts)
        ts = ts[:a.max_tries]
        have = [x for x in done if x["repo"] == r]
        todo = [t for t in ts if t not in {x["instance_id"] for x in have}]
        ok = sum(x["reproduced"] for x in have)

        def one(t):
            inst = v1_task.load_task(t)
            W = sorted(c["cid"] for c in sample_candidates(t, run) if c["label"] == 0)
            cid = random.Random(f"ceiling-{t}").choice(W)
            patch = next(c["patch"] for c in sample_candidates(t, run) if c["cid"] == cid)
            res = replay(rows[t], inst, patch, tmp_root)
            if inst["docker_image"] not in local:
                subprocess.run(["docker", "rmi", inst["docker_image"]], capture_output=True)
            return {"instance_id": t, "repo": r, "cid": cid, "reproduced": res.get("status") == "OK" and res.get("n_failed", 0) > 0, **res}
        i = 0
        while ok < a.per_repo and i < len(todo):
            batch, i = todo[i:i + a.workers], i + a.workers
            with ThreadPoolExecutor(a.workers) as ex, f.open("a") as fh:
                for row in ex.map(one, batch):
                    if ok < a.per_repo or not row["reproduced"]:
                        fh.write(json.dumps(row) + "\n"); fh.flush()
                    ok += row["reproduced"]
                    print(r, row["instance_id"][:50], row["status"], row.get("n_failed"), flush=True)
        print(f"[{r}] reproduced {ok}", flush=True)
    shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    main()
