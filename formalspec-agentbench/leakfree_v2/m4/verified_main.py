"""Run an M4 module on SWE-bench Verified: python3 m4/verified_main.py <module> <args...>"""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402

verified_task.install()
mod = sys.argv[1]
sys.argv = [str(HERE / f"{mod}.py")] + sys.argv[2:]
runpy.run_path(str(HERE / f"{mod}.py"), run_name="__main__")
