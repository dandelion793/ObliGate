#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING S4_CAP
D=/ARTIFACT/formalspec-paper/experiments/v3_frozen
DATA=/ARTIFACT/datasets/verified_fresh
export VERIFIED_AGENTS=20251120_livesweagent_gemini-3-pro-preview,20251015_Prometheus_v1.2.1_gpt5,20251014_Lingxi_kimi_k2,20250930_zai_glm4-6
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/verified_setup.py $DATA $D/run_generic > $D/setup.log 2>&1 || { echo SETUP_FAIL >> $D/setup.log; exit 1; }
cp $D/pilot30.json $D/run_generic/tasks.json
mkdir -p $D/run_diff/tasks && cp -r $D/run_generic/candidates $D/run_generic/tasks.json $D/run_diff/
for t in $(python3 -c "import json;print(' '.join(json.load(open('$D/pilot30.json'))))"); do mkdir -p $D/run_diff/tasks/$t; cp -r $D/run_generic/tasks/$t/A4 $D/run_diff/tasks/$t/; done
python3 m4/gen_requirements.py $D/run_generic/tasks.json $D/requirements.json --cap-usd 1.0 --parallel 6 > $D/genreq.log 2>&1
export VERIFIED=1 M7_REQUIREMENTS=$D/requirements.json
python3 -c "
import json; t=json.load(open('$D/pilot30.json'))
for i in range(3): json.dump(t[i::3], open(f'$D/lane{i}.json','w'))"
for i in 0 1 2; do python3 m4/probes_v3.py $D/lane$i.json --run generic=$D/run_generic --run diff=$D/run_diff --workers 2 > $D/probes_lane$i.log 2>&1 & done
env -u M7_REQUIREMENTS python3 m4/testgrad_verified.py $D/run_generic $D/pilot30.json $D/testgrad --cap-usd 4.5 --parallel 2 > $D/testgrad.log 2>&1 &
wait
for v in generic diff; do python3 m4/verified_main.py oracle $D/run_$v $D/pilot30.json $D/oracle_$v.jsonl --checker-only > $D/oracle_$v.log 2>&1; done
python3 m4/verified_main.py llm_judge $D/run_generic $D/pilot30.json $D/judge.jsonl > $D/judge.log 2>&1
echo DONE >> $D/judge.log
