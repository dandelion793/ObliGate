#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
export LLM_MODEL=glm-5.1 LLM_PRICE=1.40,4.40 LLM_TIMEOUT=600
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
# ObliGate chain (cap $13 in total)
python3 m4/gen_requirements.py /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/requirements.json --cap-usd 7 --parallel 6 > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/genreq_resume.log 2>&1
export M7_REQUIREMENTS=/ARTIFACT/formalspec-paper/experiments/m8_glm_verified/requirements.json
LLM_CAP_USD=0.3 python3 m4/verified_setup.py /ARTIFACT/datasets/testgrad_setting /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/setup_resume2.log 2>&1
python3 -c "
import json; t=json.load(open('/ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/tasks.json'))
for i in range(3): json.dump(t[i::3], open(f'/ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/lane{i}.json','w'))"
for i in 0 1 2; do LLM_CAP_USD=4.5 python3 m4/verified_main.py probes /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/lane$i.json --workers 2 > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/probes_$i.log 2>&1 & done
wait
LLM_CAP_USD=0.5 python3 m4/verified_main.py oracle /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/oracle.jsonl --checker-only > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/oracle.log 2>&1
LLM_CAP_USD=3 python3 m4/verified_main.py llm_judge /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/judge.log 2>&1
python3 m4/verified_eval.py /ARTIFACT/datasets/testgrad_setting /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/oracle.jsonl /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/obligate_result.txt 2>&1
echo OBLIGATE_DONE >> /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/obligate_result.txt
# TestGRAD (problem statement only: no generated requirements)
unset M7_REQUIREMENTS
python3 m4/testgrad_verified.py /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/datasets/testgrad_setting/contested.json /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/testgrad --cap-usd 30 --parallel 3 > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/testgrad.log 2>&1
python3 m4/testgrad_verified_eval.py /ARTIFACT/datasets/testgrad_setting /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/testgrad > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/testgrad_result.txt 2>&1
echo ALL_DONE >> /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/testgrad_result.txt
