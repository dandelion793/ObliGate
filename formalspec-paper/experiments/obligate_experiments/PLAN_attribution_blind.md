# Label-blind checker error attribution — frozen 2026-11-23 before any output
Replaces the label-shown design (kappa 0.12, hindsight bias; `reports/attribution.md`). Same 183 wrong decisions
(Original 63, S4 77, EFCS B2 11, EFCS B1 32). Development data; diagnosis only.

## Blind questions (Qwen-Plus and GLM-5.1, thinking off, temperature 0, independently)
Shown: change request, probe source, base result, the distinct candidate results labelled R1..Rk (random order, no
counts, NO correctness, NO checker decision), candidate diffs (test files removed, 1500 chars each, not linked to Rk).
Asked:
Q1 artifact: do the results differ because of the environment, harness or the probe's own misuse rather than the
   patches' behaviour? (yes/no)
Q2 relevant: is the property on which they differ something the change request asks about or needs? (yes/no)
Q3 determined: does the change request's text determine which results are acceptable? (yes/no) and, if yes, the
   acceptable results.

## Category per classifier (rule, no LLM)
Q1 yes -> Execution Artifact; else Q2 no -> Irrelevant Difference; else Q3 no -> Specification Gap;
else compare the blind acceptable set with the hidden-test labels ("correct results" = results produced by at least
one correct candidate):
- accepts every correct result and no result produced only by incorrect candidates -> Incorrect Interpretation
  (the request carried the information; the checker misread it);
- otherwise -> Specification-Test Conflict (the request appears to determine the behaviour, but the hidden tests
  reward a different one).
Final category = agreement of the two classifiers; disagreement -> unresolved (no human review).

## Report
Per source and pooled (Original+S4 vs EFCS): agreed category shares with Wilson 95% CIs, unresolved, Cohen's kappa;
per-classifier marginals. Also: Q3 "determined" rate per classifier.

## Decision rule (fixed now)
If Specification Gap + Specification-Test Conflict is the largest agreed group -> the bottleneck is the oracle
(information), not checker reasoning. If Incorrect Interpretation is largest -> checker improvement remains open.
If kappa < 0.4, report as inconclusive.
Budget ~ $1; 3 concurrent workers (host process limit).
