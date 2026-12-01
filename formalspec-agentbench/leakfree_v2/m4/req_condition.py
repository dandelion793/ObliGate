"""Supplementary 1: change only the requirement information seen by the judging stages (plan: PLAN_req_ablation.md).
REQ_MODE=official (default) | none (requirements and interface emptied) | generated (from REQ_FILE json).
Usage: REQ_MODE=none python3 m4/req_condition.py m4/llm_judge.py <args...>
"""
import json
import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import v1_task  # noqa: E402

_orig = v1_task.load_task
MODE = os.environ.get("REQ_MODE", "official")
GEN = json.loads(Path(os.environ["REQ_FILE"]).read_text()) if MODE == "generated" else {}


def load_task(iid):
    inst = dict(_orig(iid))
    if MODE == "none":
        inst["requirements"], inst["interface"] = "", ""
    elif MODE == "generated":
        g = GEN.get(iid, {})
        inst["requirements"], inst["interface"] = g.get("requirements", ""), g.get("interface", "")
    return inst


v1_task.load_task = load_task
script = sys.argv[1]
sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
