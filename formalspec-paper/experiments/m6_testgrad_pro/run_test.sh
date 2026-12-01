#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/testgrad.py /ARTIFACT/formalspec-paper/experiments/m4_decisive/run /ARTIFACT/formalspec-paper/experiments/m4_decisive/test_done.json /ARTIFACT/formalspec-paper/experiments/m6_testgrad_pro/test --cap-usd 27.5 --parallel 3
