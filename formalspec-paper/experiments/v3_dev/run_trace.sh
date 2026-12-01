#!/bin/bash
# Direction 2 diagnostic: line tracing of the existing Verified probes (no LLM). Plan: v3_dev/PLAN.md "Directions 1-3".
export VERIFIED=1
D=/ARTIFACT/formalspec-paper/experiments/v3_dev
cd /ARTIFACT/formalspec-agentbench/leakfree_v2
for v in generic diff; do
  for i in 0 1 2; do python3 m4/probe_trace.py $D/run_$v $D/lane$i.json $D/trace_$v --workers 2 > $D/trace_${v}_$i.log 2>&1 & done
  wait
done
echo DONE > $D/trace_done.txt
