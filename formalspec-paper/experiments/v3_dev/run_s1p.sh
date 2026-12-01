#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING
export VERIFIED=1 M7_REQUIREMENTS=/ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/requirements.json
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 -c "
import json; t=json.load(open('/ARTIFACT/formalspec-paper/experiments/v3_dev/run_generic/tasks.json'))
for i in range(3): json.dump(t[i::3], open(f'/ARTIFACT/formalspec-paper/experiments/v3_dev/lane{i}.json','w'))"
for i in 0 1 2; do python3 m4/probes_v3.py /ARTIFACT/formalspec-paper/experiments/v3_dev/lane$i.json --run generic=/ARTIFACT/formalspec-paper/experiments/v3_dev/run_generic --run scenario=/ARTIFACT/formalspec-paper/experiments/v3_dev/run_scenario --workers 2 > /ARTIFACT/formalspec-paper/experiments/v3_dev/probes_lane$i.log 2>&1 & done
wait
for v in generic scenario; do python3 m4/verified_main.py oracle /ARTIFACT/formalspec-paper/experiments/v3_dev/run_$v /ARTIFACT/formalspec-paper/experiments/v3_dev/run_$v/tasks.json /ARTIFACT/formalspec-paper/experiments/v3_dev/oracle_$v.jsonl --checker-only > /ARTIFACT/formalspec-paper/experiments/v3_dev/oracle_$v.log 2>&1; done
echo DONE >> /ARTIFACT/formalspec-paper/experiments/v3_dev/oracle_scenario.log
