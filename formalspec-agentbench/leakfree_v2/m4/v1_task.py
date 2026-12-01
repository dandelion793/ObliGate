"""M4: repair-time instances for SWE-bench Pro V1 tasks (SWEPatchTest labels are V1).

Only fields that the SWE-bench Pro protocol shows an agent are exposed: the problem
statement, requirements, and interface, plus the repository, base commit, and image.
Hidden fields (patch, test_patch, FAIL_TO_PASS, PASS_TO_PASS, before_repo_set_cmd,
selected_test_files_to_run) never leave this module.
"""
from __future__ import annotations

import sys
from functools import lru_cache

sys.path.insert(0, "/ARTIFACT/SWE-bench_Pro-os")
from helper_code.image_uri import get_dockerhub_image_uri  # noqa: E402

from v2_task import TEST_ENV  # noqa: E402  (same source-tree import paths as V2)

ALLOWED_KEYS = {"instance_id", "repo", "base_commit", "problem_statement", "requirements",
                "interface", "repo_language", "docker_image", "dockerhub_tag", "test_env"}


@lru_cache(maxsize=1)
def _rows() -> dict:
    from datasets import load_dataset
    ds = load_dataset("ScaleAI/SWE-bench_Pro", "v1", split="test")
    keep = ["instance_id", "repo", "base_commit", "problem_statement", "requirements", "interface", "repo_language"]
    return {r["instance_id"]: {k: r[k] for k in keep} for r in ds.select_columns(keep)}


def load_task(instance_id: str) -> dict:
    r = _rows()[instance_id]
    image = get_dockerhub_image_uri(instance_id, "jefzda", r["repo"])
    inst = {**r, "requirements": r["requirements"] or "", "interface": r["interface"] or "",
            "docker_image": image, "dockerhub_tag": image.rsplit(":", 1)[-1],
            "test_env": TEST_ENV.get(r["repo"], {})}
    assert set(inst) <= ALLOWED_KEYS
    return inst


def instruction_text(inst: dict) -> str:
    """The same task text every test generator receives."""
    return (f"{inst['problem_statement'].strip()}\n\n## Requirements\n{inst['requirements'].strip()}\n\n"
            f"## New Interfaces\n{inst['interface'].strip()}")
