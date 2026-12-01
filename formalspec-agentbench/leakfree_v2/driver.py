"""Leak-free FormalSpec driver for SWE-bench Pro V2.

Per instance:
  1. v2_task.load_task: instruction.md + sanitized image only
  2. gen_repro.generate: obligation-driven reproduction tests, kept if they fail on base
  3. sanitized instance.json: the generated tests stand in for the hidden FAIL_TO_PASS
  4. the existing collector stages (trace, stage1, spec localization), unchanged
  5. run_pipeline.py (copied; image source + model.patch export changed), variant full | no-contract
  6. results/<variant>/<iid>/model.patch, later graded by Harbor (grade.py)

Usage: python3 driver.py --ids ids.txt --variant full --out <dir> [--n-proposals 2]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLLECTOR = HERE.parent / "new_swe_method" / "base_fail_to_pass_collector"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "new_swe_method_obligation"))

import v2_task  # noqa: E402
import gen_repro  # noqa: E402
import run_pipeline as rp  # noqa: E402
import batch_pipeline as bp  # noqa: E402  (stage helpers only; they take run_dir explicitly)


def _base_commits() -> dict:
    from datasets import load_dataset
    ds = load_dataset("ScaleAI/SWE-bench_Pro", split="test")  # V2 default config; public metadata
    return dict(zip(ds["instance_id"], ds["base_commit"]))


def sanitized_instance(inst: dict, repro: dict) -> dict:
    """Repair-time instance: whitelist fields plus the self-generated tests."""
    s = dict(inst)
    b = inst["base_commit"]
    s["fail_to_pass"] = repro["fail_on_base"]
    s["pass_to_pass"] = []
    s["selected_test_files_to_run"] = [repro["test_path"]]
    s["test_patch"] = Path(repro["patch_path"]).read_text()
    s["patch"] = ""  # gold patch never enters the repair-time instance
    s["before_repo_set_cmd"] = (f"git reset --hard {b}\ngit clean -fd\ngit checkout -q {b}\n"
                                # one shell-free line: the collector runs these via shlex.split, run_tests_docker via bash -e
                                'bash -c "test -f /output/repro.patch && git apply /output/repro.patch || true"')
    return s


def collect(inst: dict, run_dir: Path, log) -> bool:
    xvfb = "qutebrowser" in inst["instance_id"]
    cmd = "python3 /scripts/docker_collect_runner.py --instance-json /output/instance.json --output-dir /output"
    if xvfb:
        cmd = "Xvfb :99 -screen 0 1024x768x24 &>/dev/null & sleep 1 && DISPLAY=:99 " + cmd + " --xvfb"
    import os
    cmd += f"; rc=$?; chown -R {os.getuid()}:{os.getgid()} /output; exit $rc"  # files created as root
    envs = [x for k, v in inst.get("test_env", {}).items() for x in ("-e", f"{k}={v}")]
    r = subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "", *envs,
                        "-v", f"{COLLECTOR}:/scripts:ro", "-v", f"{run_dir}:/output",
                        inst["docker_image"], "/bin/bash", "-c", cmd],
                       stdout=log, stderr=log, timeout=900)
    return r.returncode == 0 and (run_dir / "summary.json").exists()


def process(iid: str, base: str, variant: str, out: Path, n_proposals: int) -> dict:
    t0 = time.time()
    run_dir = out / "runs" / iid                      # shared by variants: repro + traces
    res_dir = out / "results" / variant / iid
    run_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)
    log = open(res_dir / "driver.log", "a")
    row = {"instance_id": iid, "variant": variant}
    try:
        inst = v2_task.load_task(iid, base)
        rp._reset_token_usage()
        repro_json = run_dir / "repro" / "repro.json"
        if repro_json.exists():
            repro = json.loads(repro_json.read_text())
        else:
            repro = gen_repro.generate(inst, run_dir / "repro")
            repro["tokens"] = dict(rp._TOKEN_USAGE)
            repro_json.write_text(json.dumps(repro, indent=2))
        row["repro"] = {k: repro.get(k) for k in ("n_tests", "fail_on_base", "pass_on_base", "wrong_reason", "attempt")}
        row["repro_tokens"] = repro.get("tokens", {})
        if not repro["fail_on_base"]:
            row["status"] = "no_valid_repro_tests"
            return row

        (run_dir / "repro.patch").write_text(Path(repro["patch_path"]).read_text())
        (run_dir / "instance.json").write_text(json.dumps(sanitized_instance(inst, repro), indent=2))

        if not (run_dir / "summary.json").exists():
            row["collect_ok"] = collect(inst, run_dir, log)
            if not row["collect_ok"]:
                row["status"] = "collect_failed"
                return row
            bp._build_import_index(run_dir)
            bp._build_trace_graph(run_dir, Path(log.name))
            bp._stage1(run_dir, 20, Path(log.name))
            if not bp._localize_with_spec(run_dir, 20, Path(log.name)):
                bp._stage1b(run_dir, 20, Path(log.name))

        # The repair loop must also keep the module's existing passing tests green. They join the
        # must-pass set inside run_tests_docker only, so tracing/causal ranking stay on repro tests.
        regress = repro.get("regression_tests", [])
        s = sanitized_instance(inst, repro)
        s["regression_tests"] = regress  # test runner only; localization/contract use fail_to_pass
        (run_dir / "instance.json").write_text(json.dumps(s, indent=2))
        row["n_regression_tests"] = len(regress)
        cmd = [sys.executable, str(HERE / "run_pipeline.py"), "--run-dir", str(run_dir),
               "--n-proposals", str(n_proposals), "--output-dir", str(res_dir)]
        if variant != "full":
            cmd += ["--ablation", variant]
        r = subprocess.run(cmd, stdout=log, stderr=log, timeout=5400)
        rep_path = res_dir / "pipeline_report.json"
        if rep_path.exists():
            rep = json.loads(rep_path.read_text())
            sel = rep.get("selection") or {}
            row.update(status="ok", pipeline_rc=r.returncode,
                       self_check_repro_pass=f"{sel.get('fail_to_pass', 0)}/{sel.get('fail_to_pass_total', 0)}",
                       pipeline_tokens=rep.get("token_usage", {}),
                       model_patch_bytes=(res_dir / "model.patch").stat().st_size if (res_dir / "model.patch").exists() else 0)
        else:
            row.update(status="pipeline_failed", pipeline_rc=r.returncode)
        return row
    except Exception as e:  # record, never hide
        row.update(status="error", error=f"{type(e).__name__}: {e}"[:500])
        return row
    finally:
        row["elapsed_s"] = round(time.time() - t0, 1)
        log.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True)
    ap.add_argument("--variant", default="full", choices=["full", "no-contract"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-proposals", type=int, default=2)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    results = out / f"results_{a.variant}.jsonl"
    done = {json.loads(l)["instance_id"] for l in results.open()} if results.exists() else set()
    base = _base_commits()
    for iid in [l.strip() for l in open(a.ids) if l.strip()]:
        if iid in done:
            print(f"[skip] {iid}")
            continue
        print(f"[run ] {a.variant} {iid}", flush=True)
        row = process(iid, base[iid], a.variant, out, a.n_proposals)
        print(f"       -> {row.get('status')} {row.get('self_check_repro_pass', '')} {row['elapsed_s']}s", flush=True)
        with results.open("a") as f:
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
