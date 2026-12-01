"""Leak-free loader for SWE-bench Pro V2 Harbor tasks.

Repair-time code may only see what the official locked protocol shows an agent:
`instruction.md` (PR description, requirements, new interfaces) and the sanitized
container image. This module is the only place that touches a task directory, and
it never opens `tests/` or `solution/`.
"""
from __future__ import annotations

import re
from pathlib import Path

V2_TASKS = Path("/ARTIFACT/SWE-bench_Pro-os/v2/tasks")

# Fields a repair-time instance may carry (AUDIT.md §2 whitelist).
ALLOWED_KEYS = {
    "instance_id", "repo", "base_commit", "problem_statement", "requirements",
    "interface", "repo_language", "docker_image", "dockerhub_tag", "test_env",
}
FORBIDDEN_PARTS = {"tests", "solution"}

# Inside the V2 images some projects are also pip-installed; tests must import the source
# tree in /app (which patches modify), not the installed copy.
TEST_ENV = {
    "ansible/ansible": {"PYTHONPATH": "/app/lib:/app/test/lib:/app/test"},
    # As in the official SWE-bench Pro run scripts: Qt must run headless under Xvfb.
    "qutebrowser/qutebrowser": {"DISPLAY": ":99", "QT_QPA_PLATFORM": "offscreen",
                                "QTWEBENGINE_CHROMIUM_FLAGS": "--no-sandbox --disable-dev-shm-usage --disable-gpu --disable-software-rasterizer"},
}


def _guarded_read(path: Path) -> str:
    rel = path.resolve().relative_to(V2_TASKS.resolve())
    if FORBIDDEN_PARTS & set(rel.parts):
        raise PermissionError(f"leak guard: repair-time read of hidden path {rel}")
    return path.read_text()


def _split_instruction(text: str) -> tuple[str, str, str]:
    m = re.search(r"<pr_description>(.*)</pr_description>", text, re.S)
    body = m.group(1) if m else text
    req = re.search(r"^## Requirements\s*$", body, re.M)
    itf = re.search(r"^## New Interfaces\s*$", body, re.M)
    if not (req and itf and req.start() < itf.start()):
        raise ValueError("instruction.md lacks Requirements / New Interfaces sections")
    problem = body[:req.start()].strip()
    requirements = body[req.end():itf.start()].strip()
    interface = body[itf.end():].strip()
    return problem, requirements, interface


def load_task(instance_id: str, base_commit: str) -> dict:
    """Build the repair-time instance. `base_commit` comes from the public dataset metadata."""
    task_dir = V2_TASKS / instance_id
    problem, requirements, interface = _split_instruction(_guarded_read(task_dir / "instruction.md"))
    dockerfile = _guarded_read(task_dir / "environment" / "Dockerfile")
    image = re.search(r"^FROM\s+(\S+)", dockerfile, re.M).group(1)
    owner, name = instance_id.removeprefix("instance_").split("__", 1)
    repo = f"{owner}/{name.split('-', 1)[0]}"
    inst = {
        "instance_id": instance_id,
        "repo": repo,
        "base_commit": base_commit,
        "problem_statement": problem,
        "requirements": requirements,
        "interface": interface,
        "repo_language": "python",
        "docker_image": image,
        "dockerhub_tag": image.rsplit(":", 1)[-1],
        "test_env": TEST_ENV.get(repo, {}),
    }
    assert set(inst) <= ALLOWED_KEYS
    return inst
