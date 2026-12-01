set -a; . ~/.secrets/api_keys.env; set +a
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/verified_setup.py /ARTIFACT/datasets/testgrad_setting /ARTIFACT/formalspec-paper/experiments/m5_verified/run > /ARTIFACT/formalspec-paper/experiments/m5_verified/setup.log 2>&1 || { echo SETUP_FAIL >> /ARTIFACT/formalspec-paper/experiments/m5_verified/setup.log; exit 1; }
python3 -c "
import json; t=json.load(open('/ARTIFACT/datasets/testgrad_setting/contested.json'))
json.dump(t, open('/ARTIFACT/formalspec-paper/experiments/m5_verified/run/tasks.json','w'))
for i in range(3): json.dump(t[i::3], open(f'/ARTIFACT/formalspec-paper/experiments/m5_verified/run/lane{i}.json','w'))"
for i in 0 1 2; do python3 m4/verified_main.py probes /ARTIFACT/formalspec-paper/experiments/m5_verified/run /ARTIFACT/formalspec-paper/experiments/m5_verified/run/lane$i.json --workers 2 > /ARTIFACT/formalspec-paper/experiments/m5_verified/probes_$i.log 2>&1 & done
wait
python3 m4/verified_main.py oracle /ARTIFACT/formalspec-paper/experiments/m5_verified/run /ARTIFACT/formalspec-paper/experiments/m5_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m5_verified/oracle.jsonl --checker-only > /ARTIFACT/formalspec-paper/experiments/m5_verified/oracle.log 2>&1
python3 m4/verified_main.py llm_judge /ARTIFACT/formalspec-paper/experiments/m5_verified/run /ARTIFACT/formalspec-paper/experiments/m5_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m5_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m5_verified/judge.log 2>&1
python3 m4/verified_eval.py /ARTIFACT/datasets/testgrad_setting /ARTIFACT/formalspec-paper/experiments/m5_verified/run /ARTIFACT/formalspec-paper/experiments/m5_verified/oracle.jsonl /ARTIFACT/formalspec-paper/experiments/m5_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m5_verified/result.txt 2>&1
echo DONE >> /ARTIFACT/formalspec-paper/experiments/m5_verified/result.txt
