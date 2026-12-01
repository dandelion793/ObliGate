"""SWE-bench Verified instances in the shape of v1_task (TestGRAD comparison, experiments/m5_verified/PLAN.md).

Only the problem statement, repository, base commit, and image are exposed. Verified has no requirements or
interface fields, so they are empty. Hidden fields (patch, test_patch, FAIL_TO_PASS, PASS_TO_PASS) never leave here.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache

TESTBED_PATH = "/opt/miniconda3/envs/testbed/bin:/opt/miniconda3/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"


@lru_cache(maxsize=1)
def _rows() -> dict:
    from datasets import load_dataset
    ds = load_dataset("princeton-nlp/SWE-bench_Verified", split="test")
    keep = ["instance_id", "repo", "base_commit", "problem_statement", "version"]  # version selects the harness test command
    return {r["instance_id"]: {k: r[k] for k in keep} for r in ds.select_columns(keep)}


@lru_cache(maxsize=1)
def _generated() -> dict:
    """M7 only: LLM-generated requirements/interface (env M7_REQUIREMENTS); empty otherwise."""
    p = os.environ.get("M7_REQUIREMENTS")
    return json.loads(open(p).read()) if p else {}


def load_task(instance_id: str) -> dict:
    r = _rows()[instance_id]
    g = _generated().get(instance_id, {})
    image = "swebench/sweb.eval.x86_64." + instance_id.replace("__", "_1776_").lower() + ":latest"
    return {**r, "requirements": g.get("requirements", ""), "interface": g.get("interface", ""), "repo_language": "python", "docker_image": image,
            "dockerhub_tag": "latest", "test_env": {"PATH": TESTBED_PATH}}


def install() -> None:
    """Route every v1_task.load_task call in the M4 modules to Verified."""
    import v1_task
    v1_task.load_task = load_task
