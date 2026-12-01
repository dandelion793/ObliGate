#!/bin/bash
# Baseline: SWE-bench Pro V2 locked mini-swe-agent (official tooling) on Qwen Plus, then the
# protocol's fresh-sandbox re-grade. Keys come from the environment (never on the command line,
# which other users on this shared server can read via ps).
# Usage: bash run_baseline_mini.sh <ids.txt> <experiment dir> [job name]
set -u
IDS=$1; OUT=$(realpath "$2"); JOB=${3:-mini-qwen}
V2=/ARTIFACT/SWE-bench_Pro-os/v2
H=/ARTIFACT/.tools/harbor-venv/bin/harbor
. ~/.secrets/api_keys.env
export MSWEA_API_KEY="$QWEN_API_KEY" OPENAI_API_KEY="$QWEN_API_KEY"
export OPENAI_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1 MSWEA_COST_TRACKING=ignore_errors
export PYTHONPATH=$V2/tooling
INC=$(sed 's/^/-i /' "$IDS" | tr '\n' ' ')
mkdir -p "$OUT/harbor_jobs"
$H run -p $V2/tasks $INC -e docker -n 4 \
  -a locked_mini_swe:LockedMiniSwe -m openai/qwen-plus \
  --ak config_file=/ARTIFACT/formalspec-agentbench/leakfree_v2/configs/mini_toolcall_qwen.yaml \
  --ae MSWEA_COST_TRACKING=ignore_errors \
  --ae 'OPENAI_API_KEY=${QWEN_API_KEY}' --ae 'OPENAI_API_BASE=${OPENAI_API_BASE}' \
  --allow-agent-host dashscope.aliyuncs.com \
  --job-name "$JOB" --jobs-dir "$OUT/harbor_jobs"
# Authoritative score: re-grade every captured diff on a pristine image
$H run -p $V2/tasks $INC -e docker -n 4 \
  -a patch_replay:PatchReplayAgent --ak source_job="$OUT/harbor_jobs/$JOB" \
  --job-name "$JOB-regrade" --jobs-dir "$OUT/harbor_jobs"
