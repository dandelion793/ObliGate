#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
M7_REQUIREMENTS=/ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/requirements.json python3 m4/checker_v3.py verified /ARTIFACT/formalspec-paper/experiments/m5_verified/run /ARTIFACT/datasets/testgrad_setting/contested.json /ARTIFACT/formalspec-paper/experiments/v3_dev/s1_v7.jsonl > /ARTIFACT/formalspec-paper/experiments/v3_dev/s1_v7.log 2>&1
M7_REQUIREMENTS=/ARTIFACT/formalspec-paper/experiments/m8_glm_verified/requirements.json python3 m4/checker_v3.py verified /ARTIFACT/formalspec-paper/experiments/m8_glm_verified/run /ARTIFACT/datasets/testgrad_setting/contested.json /ARTIFACT/formalspec-paper/experiments/v3_dev/s1_v8.jsonl > /ARTIFACT/formalspec-paper/experiments/v3_dev/s1_v8.log 2>&1
python3 m4/checker_v3.py pro /ARTIFACT/formalspec-paper/experiments/m4_decisive/run /ARTIFACT/formalspec-paper/experiments/m4_decisive/test_done.json /ARTIFACT/formalspec-paper/experiments/v3_dev/s1_p.jsonl > /ARTIFACT/formalspec-paper/experiments/v3_dev/s1_p.log 2>&1
echo DONE >> /ARTIFACT/formalspec-paper/experiments/v3_dev/s1_p.log
