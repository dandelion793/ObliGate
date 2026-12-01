"""Official grading of leak-free patches with SWE-bench Pro V2's own verifier.

Packages results/<variant>/<iid>/model.patch in the job layout PatchReplayAgent reads
(<job>/instance_*/result.json + agent/model.patch), then runs
`harbor ... -a patch_replay:PatchReplayAgent` so each patch is applied to a pristine image
and judged by the unchanged hidden tests. This is the only step that sees hidden tests.

Usage: python3 grade.py --out <experiment dir> --variant full [-n 4]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

V2 = Path("/ARTIFACT/SWE-bench_Pro-os/v2")
HARBOR = "/ARTIFACT/.tools/harbor-venv/bin/harbor"


def package(out: Path, variant: str) -> tuple[Path, list[str]]:
    src_job = out / "replay_src" / variant
    ids = []
    for res in sorted((out / "results" / variant).iterdir()):
        mp = res / "model.patch"
        d = src_job / res.name
        (d / "agent").mkdir(parents=True, exist_ok=True)
        (d / "agent" / "model.patch").write_text(mp.read_text() if mp.exists() else "")
        (d / "result.json").write_text(json.dumps({"task_name": f"swebench-pro/{res.name}"}))
        ids.append(res.name)
    return src_job, ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--variant", required=True)
    ap.add_argument("-n", type=int, default=4)
    a = ap.parse_args()
    out = Path(a.out).resolve()
    src_job, ids = package(out, a.variant)
    cmd = [HARBOR, "run", "-p", str(V2 / "tasks")]
    for i in ids:
        cmd += ["-i", i]
    cmd += ["-e", "docker", "-n", str(a.n), "-a", "patch_replay:PatchReplayAgent",
            "--ak", f"source_job={src_job}", "--job-name", f"grade-{a.variant}",
            "--jobs-dir", str(out / "harbor_jobs")]
    env = dict(os.environ, PYTHONPATH=str(V2 / "tooling"))
    subprocess.run(cmd, env=env, check=False)
    rewards = {}
    for rj in (out / "harbor_jobs" / f"grade-{a.variant}").glob("*/result.json"):
        r = json.loads(rj.read_text())
        name = r.get("task_name", "").split("/")[-1]
        vr = (r.get("verifier_result") or {}).get("rewards") or {}
        if name:
            rewards[name] = vr.get("reward")
    (out / f"graded_{a.variant}.json").write_text(json.dumps(rewards, indent=2))
    print(json.dumps(rewards, indent=2))


if __name__ == "__main__":
    main()
