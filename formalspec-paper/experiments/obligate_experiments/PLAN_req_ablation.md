# Supplementary 1: requirement-information ablation on the same Pro tasks — frozen 2026-11-24 before any output

Question: holding tasks, candidate patches, probes and their execution results fixed, does the requirement information
given to the judging stages change judgement reliability? This estimates the effect on the JUDGEMENT stages only
(checker + review J), not on the full pipeline (probes are not regenerated).

## Tasks
Pro test 80 (`m4_decisive/test_done.json`) restricted, label-free, to tasks with >= 1 checker-queried probe in the M4
v2 run; first 25 by SHA256("obligate-reqablation-20261124|" + task). File `samples/req_ablation25.json`.

## Conditions (everything else identical: M4 v2 probes and executions, v2 checker prompt, review prompt, Qwen-Plus)
- P1 issue + official requirements + interface: the existing M4 v2 verdicts (`test_oracle.jsonl`) and review
  (`test_judge.jsonl`), same model and prompts at temperature 0 (reused, not rerun; stated as a limitation).
- P2 issue only: requirements and interface emptied for the checker and the review.
- P3 issue + generated requirements: requirements and interface written by `m4/gen_requirements.py` (M7 settings,
  issue + read-only repository tools, no official requirements, no patches) replace the official ones.

## Metrics (balanced pool c0-7/w0-7; selection on the 120 seeded 1+3 subsets, as in M4)
Checker: separating verdicts per task (decidable evidence), helpful share, false-rejection share (correct candidates
rejected / correct candidates judged). Selection: J alone, E alone, F(E,J). Paired task bootstrap (10,000) for
P2-P1, P3-P1, P3-P2.

## Interpretation rule (fixed now)
Support for "requirement information drives judgement reliability" if P2 < P1 on F(E,J) AND on either J or checker
helpful share, with the F(E,J) CI excluding 0. If P2 ~ P1 (CI includes 0 and |mean| < 0.03), the central claim is
narrowed to a cross-benchmark association. P3 is reported as whether generated requirements recover P1.

## Budget and load
~ $3 (review ~$1.3, checker ~$0.6, ledgers ~$1); hard stop $4. <= 4 concurrent LLM workers, no Docker.
Work dir: `req_ablation/` with symlinks to `m4_decisive/run` task dirs (the frozen run is read only).

## Result (2026-11-24; `results/req_ablation.txt`, `m4/req_ablation_eval.py`) — rule: neither support nor "narrow"; direction OPPOSITE to the hypothesis
| | separating verdicts/task | checker helpful | false-rejection share | J | E | F(E,J) |
|---|---|---|---|---|---|---|
| P1 issue + official requirements (reused M4 v2) | 7.36 | 68% (115/54) | 0.405 | 0.339 | 0.370 | 0.384 |
| P2 issue only | 7.28 | 65% (110/58) | 0.419 | 0.349 | 0.369 | 0.442 |
| P3 issue + generated requirements | 7.32 | 63% (107/63) | 0.407 | 0.270 | 0.355 | 0.346 |
P2-P1: F +0.058 [-0.012, +0.133], J +0.009, E -0.001. P3-P1: F -0.039, J -0.070 [-0.168, +0.022].
P3-P2: F -0.097 [-0.179, -0.034] (CI excludes 0), J -0.079 [-0.180, +0.002].
Reading: on the same 25 Pro tasks, candidates and probe executions, removing the official requirements from the
judging stages did not lower judgement reliability (checker helpful 68% -> 65%, false rejections 0.405 -> 0.419, J and
F not lower). LLM-generated requirements made the review and F worse than the issue alone. So the Pro/Verified gap is
NOT explained by the requirement text given to the judges; the central claim is narrowed to a cross-benchmark
association. Remaining candidate explanations (untested): probes were generated WITH official requirements on Pro,
V1 Pro issue texts are themselves detailed, and the candidate pools differ (SWEPatchTest pools vs four Verified agents).
Limitations: P1 reused from the original run (not rerun); 25 tasks; judgement stages only.
Spend: at most about $1.8 (sum of printed spend lines; judge/checker spend files accumulate across conditions).
