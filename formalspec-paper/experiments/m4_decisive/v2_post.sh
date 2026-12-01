#!/bin/bash
# Waits for every M4 v2 lane, then runs the LLM-only steps and the frozen evaluation once.
R=/ARTIFACT/formalspec-paper/experiments/m4_decisive
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
while tmux ls 2>/dev/null | grep -q "^m4v2_lane"; do sleep 60; done
python3 - <<'PY' > $R/v2_status.txt
import json
from pathlib import Path
R=Path('/ARTIFACT/formalspec-paper/experiments/m4_decisive'); t=json.load(open(R/'test_tasks.json'))
d=[x for x in t if (R/'run/tasks'/x/'DONE_V2.json').exists()]
json.dump(d,open(R/'test_done.json','w')); print(len(d),'of',len(t))
PY
if [ "$(cut -d' ' -f1 $R/v2_status.txt)" != "82" ]; then echo "INCOMPLETE; waiting for a decision" >> $R/v2_status.txt; exit 0; fi
python3 m4/llm_judge.py $R/run $R/test_done.json $R/test_judge.jsonl --workers 8 2>&1 | grep -v HF_TOKEN > $R/test_judge.log
python3 m4/oracle.py $R/run $R/test_done.json $R/test_oracle.jsonl --checker-only 2>&1 | grep -v HF_TOKEN > $R/test_oracle.log
python3 m4/v2_eval.py $R/run $R/test_done.json $R/test_oracle.jsonl $R/test_judge.jsonl 2>&1 | grep -v HF_TOKEN > $R/test_result.txt
echo COMPLETE >> $R/v2_status.txt
