#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING VERIFIED M7_REQUIREMENTS
O=/ARTIFACT/formalspec-paper/experiments/obligate_experiments
R=$O/req_ablation; S=$O/samples/req_ablation25.json
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
GENREQ_PRO=1 python3 m4/gen_requirements.py $S $R/generated_requirements.json --cap-usd 1.5 --parallel 3 > $R/genreq.log 2>&1
REQ_MODE=none python3 m4/req_condition.py m4/oracle.py $R/run $S $R/oracle_P2.jsonl --checker-only --workers 4 > $R/oracle_P2.log 2>&1
REQ_MODE=none python3 m4/req_condition.py m4/llm_judge.py $R/run $S $R/judge_P2.jsonl --workers 4 > $R/judge_P2.log 2>&1
REQ_MODE=generated REQ_FILE=$R/generated_requirements.json python3 m4/req_condition.py m4/oracle.py $R/run $S $R/oracle_P3.jsonl --checker-only --workers 4 > $R/oracle_P3.log 2>&1
REQ_MODE=generated REQ_FILE=$R/generated_requirements.json python3 m4/req_condition.py m4/llm_judge.py $R/run $S $R/judge_P3.jsonl --workers 4 > $R/judge_P3.log 2>&1
echo DONE > $R/DONE
