#!/bin/bash
set -a; . ~/.secrets/api_keys.env; set +a
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/testgrad_verified.py /ARTIFACT/formalspec-paper/experiments/m5_verified/run /ARTIFACT/datasets/testgrad_setting/contested.json /ARTIFACT/formalspec-paper/experiments/m6_testgrad_pro/verified --cap-usd 11 --parallel 3
