"""DeepSWE (SWEPatchTest, Python) instances in the shape of v1_task (plan: experiments/v3_deepswe/PLAN.md).
Only the task text (instruction), repository, base commit and image are exposed; requirements/interface are empty
(DeepSWE has no separate requirement field). Labels live only in the candidate pools written by deepswe_setup.py.
"""
from __future__ import annotations

import json
from functools import lru_cache

ROWS = "/ARTIFACT/datasets/deepswe_fresh/rows.json"


@lru_cache(maxsize=1)
def _rows() -> dict:
    return json.load(open(ROWS))


def load_task(instance_id: str) -> dict:
    r = _rows()[instance_id]
    return {"instance_id": instance_id, "repo": r["repo"], "base_commit": r["base_commit"],
            "problem_statement": r["problem_statement"], "requirements": "", "interface": "", "repo_language": "python",
            "docker_image": r["docker_image"], "dockerhub_tag": r["docker_image"].rsplit(":", 1)[-1], "test_env": {}}


def install() -> None:
    import v1_task
    v1_task.load_task = load_task
