#!/bin/bash
# Resume/finish the label-blind attribution even if the launching session ended (resumable: skips done ids).
set -a; . ~/.secrets/api_keys.env; set +a; unset LLM_MODEL
O=/ARTIFACT/formalspec-paper/experiments/obligate_experiments
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
while pgrep -u "$(id -un)" -f "attribution_blind.py $O/audits/attribution_blind --workers" > /dev/null; do sleep 60; done
VERIFIED=1 python3 m4/attribution_blind.py $O/audits/attribution_blind --workers 3 >> $O/logs/attribution_blind_finish.log 2>&1
echo DONE >> $O/logs/attribution_blind_finish.log
