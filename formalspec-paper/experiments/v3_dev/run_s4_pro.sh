#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING VERIFIED M7_REQUIREMENTS
export S4_CAP=2500
D=/ARTIFACT/formalspec-paper/experiments/v3_dev
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 -c "
import json; t=json.load(open('$D/run_diff_pro/tasks.json'))
for i in range(3): json.dump(t[i::3], open(f'$D/pro_lane{i}.json','w'))"
for i in 0 1 2; do python3 m4/probes_v3.py $D/pro_lane$i.json --run diff=$D/run_diff_pro --workers 3 > $D/probes_s4pro_lane$i.log 2>&1 & done
wait
python3 m4/oracle.py $D/run_diff_pro $D/run_diff_pro/tasks.json $D/oracle_diff_pro.jsonl --checker-only > $D/oracle_diff_pro.log 2>&1
echo DONE >> $D/oracle_diff_pro.log
