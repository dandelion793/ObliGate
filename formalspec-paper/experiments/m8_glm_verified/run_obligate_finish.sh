#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
export LLM_MODEL=glm-5.1 LLM_PRICE=1.40,4.40 LLM_TIMEOUT=600 LLM_THINKING=off M7_REQUIREMENTS=/ARTIFACT/formalspec-paper/experiments/m8_glm_verified/requirements.json
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
LLM_CAP_USD=1.5 python3 m4/verified_main.py oracle /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/oracle.jsonl --checker-only > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/oracle.log 2>&1
LLM_CAP_USD=2.5 python3 m4/verified_main.py llm_judge /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/judge.log 2>&1
python3 m4/verified_eval.py /ARTIFACT/datasets/testgrad_setting /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/oracle.jsonl /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/obligate_result.txt 2>&1
echo OBLIGATE_DONE >> /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/obligate_result.txt
