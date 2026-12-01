#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING S4_CAP
export VERIFIED=1 M7_REQUIREMENTS=/ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/requirements.json
O=/ARTIFACT/formalspec-paper/experiments/obligate_experiments
E=$O/efcs
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
for i in 0 1 2; do python3 m4/efcs.py $O/samples/efcs20.json $E --lane $i --lanes 3 --reassemble > $O/logs/efcs_reassemble_lane$i.log 2>&1 & done
wait
python3 -c "import json;json.dump(sorted(json.load(open('$O/samples/efcs20.json'))['tasks']),open('$E/tasks.json','w'))"
for arm in B1 B2; do python3 m4/verified_main.py oracle $E/run_$arm $E/tasks.json $E/oracle_$arm.jsonl --checker-only > $O/logs/efcs_oracle_$arm.log 2>&1; done
echo DONE > $E/DONE
