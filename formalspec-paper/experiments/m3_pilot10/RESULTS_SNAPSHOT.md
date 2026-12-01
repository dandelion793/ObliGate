# m3_pilot10 results snapshot (2026-10-17 ~19:40, ablation still running)

Frozen 10 tasks: `ids.txt` (sha256 53d1c1b9...). All official grades come from SWE-bench Pro V2's verifier via Harbor patch replay on fresh images.

| Approach | Resolved (official) | Raw file |
|---|---|---|
| mini-SWE-agent (locked, Qwen-Plus, 60 steps) | 5/10 (0ea40e, 11c177, 12734f, 00bec1, 09865f) | `baseline/harbor_jobs/mini-qwen-regrade/*/result.json` |
| FormalSpec-LF full (Qwen-Plus) | 1/10 (0ea40e) | `graded_full.json` |
| FormalSpec-LF w/o contract | pending | - |

Generated test validity (evaluation-only, `repro_vs_gold.jsonl`): 10/10 tasks got ≥1 kept test; 43/53 kept tests pass with the gold patch; 8/10 tasks have ≥1 gold-valid test; 3/10 have all tests gold-valid.
Tokens: FormalSpec-LF averages 74.7k total per task (`results_full.jsonl`); mini-SWE-agent averages ~495k input per task, ~82% cached (`baseline/harbor_jobs/mini-qwen/*/result.json`).
Note: the first gold-check run reported 19/53 because of a node-id bug for class-based tests (fixed in leakfree_v2 commit "analysis: fix node ids").
