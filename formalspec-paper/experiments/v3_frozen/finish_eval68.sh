#!/bin/bash
# After run_rest38.sh: evaluate the 38 alone and the pooled 68 (primary), per PLAN amendment 2.
D=/ARTIFACT/formalspec-paper/experiments/v3_frozen
until grep -q DONE $D/judge38.log 2>/dev/null; do sleep 300; done
for sub in r38 pooled68; do
  mkdir -p $D/$sub
  for x in run_generic run_diff testgrad; do ln -sfn $D/$x $D/$sub/$x; done
done
cp $D/oracle38_generic.jsonl $D/r38/oracle_generic.jsonl; cp $D/oracle38_diff.jsonl $D/r38/oracle_diff.jsonl; cp $D/judge38.jsonl $D/r38/judge.jsonl
cat $D/oracle_generic.jsonl $D/oracle38_generic.jsonl > $D/pooled68/oracle_generic.jsonl
cat $D/oracle_diff.jsonl $D/oracle38_diff.jsonl > $D/pooled68/oracle_diff.jsonl
cat $D/judge.jsonl $D/judge38.jsonl > $D/pooled68/judge.jsonl
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
python3 m4/v3_frozen_eval.py $D/r38 $D/rest38.json > $D/rest38_result.txt 2>&1
python3 m4/v3_frozen_eval.py $D/pooled68 $D/fresh_tasks.json > $D/pooled68_result.txt 2>&1
grep -h "spend" $D/genreq38.log $D/oracle38_*.log $D/judge38.log $D/testgrad38.log | tail -6 >> $D/pooled68_result.txt
echo DONE > $D/eval68_done.txt
