set -a; . ~/.secrets/api_keys.env; set +a
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/gen_requirements.py /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/requirements.json --cap-usd 2.5 --parallel 6 > /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/genreq.log 2>&1
export M7_REQUIREMENTS=/ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/requirements.json
python3 m4/verified_main.py oracle /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/run /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/oracle.jsonl --checker-only > /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/oracle.log 2>&1
python3 m4/verified_main.py llm_judge /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/run /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/run/tasks.json /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/judge.log 2>&1
python3 m4/verified_eval.py /ARTIFACT/datasets/testgrad_setting /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/run /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/oracle.jsonl /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/judge.jsonl > /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/result.txt 2>&1
echo DONE >> /ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/result.txt
