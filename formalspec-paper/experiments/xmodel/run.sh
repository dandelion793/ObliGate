#!/bin/bash
# Cross-model component swap (PLAN_xmodel.md). GLM-5.1, thinking off; per-process caps sum to $5.00.
set -a; . ~/.secrets/api_keys.env; set +a
unset VERIFIED M7_REQUIREMENTS S4_CAP
export LLM_MODEL=glm-5.1 LLM_THINKING=off LLM_PRICE=1.40,4.40 LLM_TIMEOUT=600
O=/ARTIFACT/formalspec-paper/experiments/xmodel; S=$O/shadow
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
# Pro (given requirements)
LLM_CAP_USD=0.60 python3 m4/oracle.py $S/pro_generic $O/tasks_pro.json $O/pro_oracle_generic.jsonl --checker-only --workers 2 > $O/pro_oracle_generic.log 2>&1
LLM_CAP_USD=0.60 python3 m4/oracle.py $S/pro_diff $O/tasks_pro.json $O/pro_oracle_diff.jsonl --checker-only --workers 2 > $O/pro_oracle_diff.log 2>&1
LLM_CAP_USD=1.30 python3 m4/llm_judge.py $S/pro_generic $O/tasks_pro.json $O/pro_judge.jsonl --workers 2 > $O/pro_judge.log 2>&1
# Verified fresh (generated requirements of the frozen run)
export VERIFIED=1 M7_REQUIREMENTS=$O/requirements_vf.json
export VERIFIED_AGENTS=20251120_livesweagent_gemini-3-pro-preview,20251015_Prometheus_v1.2.1_gpt5,20251014_Lingxi_kimi_k2,20250930_zai_glm4-6
LLM_CAP_USD=0.60 python3 m4/verified_main.py oracle $S/vf_generic $O/tasks_vf.json $O/vf_oracle_generic.jsonl --checker-only > $O/vf_oracle_generic.log 2>&1
LLM_CAP_USD=0.60 python3 m4/verified_main.py oracle $S/vf_diff $O/tasks_vf.json $O/vf_oracle_diff.jsonl --checker-only > $O/vf_oracle_diff.log 2>&1
LLM_CAP_USD=1.30 python3 m4/verified_main.py llm_judge $S/vf_generic $O/tasks_vf.json $O/vf_judge.jsonl > $O/vf_judge.log 2>&1
echo XMODEL_DONE > $O/done.txt
