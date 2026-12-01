#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING VERIFIED M7_REQUIREMENTS
export GIT_TERMINAL_PROMPT=0 TASKSET=deepswe S4_CAP=2500 LLM_PRICE=0.40,1.20
D=/ARTIFACT/formalspec-paper/experiments/v3_deepswe
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
LLM_CAP_USD=0.5 python3 m4/deepswe_setup.py $D/run_generic > $D/setup.log 2>&1 || { echo SETUP_FAIL >> $D/setup.log; exit 1; }
mkdir -p $D/run_diff/tasks && cp -r $D/run_generic/candidates $D/run_generic/tasks.json $D/run_diff/
for t in $(python3 -c "import json;print(' '.join(json.load(open('$D/run_generic/tasks.json'))))"); do mkdir -p $D/run_diff/tasks/$t; cp -r $D/run_generic/tasks/$t/A4 $D/run_diff/tasks/$t/; done
LLM_CAP_USD=1.5 python3 m4/with_task.py m4/probes_v3.py $D/run_generic/tasks.json --run generic=$D/run_generic --run diff=$D/run_diff --workers 2 > $D/probes.log 2>&1
for v in generic diff; do LLM_CAP_USD=0.6 python3 m4/with_task.py m4/oracle.py $D/run_$v $D/run_generic/tasks.json $D/oracle_$v.jsonl --checker-only --workers 4 > $D/oracle_$v.log 2>&1; done
LLM_CAP_USD=1.4 python3 m4/with_task.py m4/llm_judge.py $D/run_generic $D/run_generic/tasks.json $D/judge.jsonl --workers 4 > $D/judge.log 2>&1
echo DONE > $D/DONE
