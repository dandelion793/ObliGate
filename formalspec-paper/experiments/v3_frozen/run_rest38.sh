#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING S4_CAP
D=/ARTIFACT/formalspec-paper/experiments/v3_frozen
DATA=/ARTIFACT/datasets/verified_fresh
export VERIFIED_AGENTS=20251120_livesweagent_gemini-3-pro-preview,20251015_Prometheus_v1.2.1_gpt5,20251014_Lingxi_kimi_k2,20250930_zai_glm4-6
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/verified_setup.py $DATA $D/run_generic > $D/setup38.log 2>&1 || { echo SETUP_FAIL >> $D/setup38.log; exit 1; }
cp $D/rest38.json $D/run_generic/tasks.json
mkdir -p $D/run_diff/tasks && cp -r $D/run_generic/candidates $D/run_generic/tasks.json $D/run_diff/
for t in $(python3 -c "import json;print(' '.join(json.load(open('$D/rest38.json'))))"); do mkdir -p $D/run_diff/tasks/$t; cp -r $D/run_generic/tasks/$t/A4 $D/run_diff/tasks/$t/; done
python3 m4/gen_requirements.py $D/run_generic/tasks.json $D/requirements38.json --cap-usd 1.5 --parallel 4 > $D/genreq38.log 2>&1
export VERIFIED=1 M7_REQUIREMENTS=$D/requirements38.json
python3 -c "
import json; t=json.load(open('$D/rest38.json'))
for i in range(2): json.dump(t[i::2], open(f'$D/r38lane{i}.json','w'))"
for i in 0 1; do python3 m4/probes_v3.py $D/r38lane$i.json --run generic=$D/run_generic --run diff=$D/run_diff --workers 2 > $D/probes_r38_lane$i.log 2>&1 & done
wait
env -u M7_REQUIREMENTS python3 m4/testgrad_verified.py $D/run_generic $D/rest38.json $D/testgrad --cap-usd 4.5 --parallel 2 > $D/testgrad38.log 2>&1
for v in generic diff; do python3 m4/verified_main.py oracle $D/run_$v $D/rest38.json $D/oracle38_$v.jsonl --checker-only > $D/oracle38_$v.log 2>&1; done
python3 m4/verified_main.py llm_judge $D/run_generic $D/rest38.json $D/judge38.jsonl > $D/judge38.log 2>&1
echo DONE >> $D/judge38.log
