#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
unset LLM_MODEL LLM_THINKING VERIFIED M7_REQUIREMENTS
O=/ARTIFACT/formalspec-paper/experiments/obligate_experiments
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/relational.py verified $O/proposals/relational/verified --workers 4 > $O/logs/relational_verified.log 2>&1 &
python3 m4/relational.py pro $O/proposals/relational/pro --workers 4 > $O/logs/relational_pro.log 2>&1 &
wait
echo DONE >> $O/logs/relational_pro.log
