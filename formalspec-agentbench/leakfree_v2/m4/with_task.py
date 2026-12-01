"""Run an m4 script with v1_task.load_task routed to a dataset. Usage: TASKSET=deepswe python3 m4/with_task.py <script> <args>"""
import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
if os.environ.get("TASKSET") == "deepswe":
    import deepswe_task
    deepswe_task.install()
script = sys.argv[1]; sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
