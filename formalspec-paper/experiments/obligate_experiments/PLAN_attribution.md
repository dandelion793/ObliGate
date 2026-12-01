# Checker error attribution — frozen 2026-11-13 before any classification output

No algorithm change; existing logs only (diagnosis on development tasks; labels used only to find errors).

## Unit
One checker decision = (task, probe) whose verdict separates candidates and rejects >= 1 correct candidate (passes the
hidden tests). Sources: Original (v3_dev generic, 63), S4 (v3_dev diff, 77), EFCS B2 (11), EFCS B1 (32); 183 total.
Decisions made by the automatic PRESERVE rule (15) are included and reported separately.

## Categories (applied in this precedence order; exactly one)
1. Execution Artifact: the differing results come from the environment, the harness or the probe itself, not from
   the patches' intended behaviour (e.g. settings not configured, import/attribute/type errors caused by the probe's
   own misuse, timeouts, nondeterminism, output formatting of objects/addresses).
2. Irrelevant Difference: the results differ on behaviour that the change request does not ask to change and that is
   not needed to satisfy it (side behaviour of a patch outside the issue's scope).
3. Specification Gap: the difference is relevant to the issue, but the change request does not contain enough
   information to say which result is right (both are compatible with its text).
4. Incorrect Interpretation: the change request does determine which result is right, and the checker chose wrongly.
5. Other / cannot tell.

## Procedure
Two classifiers of different model families (Qwen-Plus and GLM-5.1, thinking off, temperature 0) independently see:
the change request, the probe source, the base result, each distinct result with the candidates that produced it,
which of them are known correct (hidden tests) and which the checker accepted, and the candidate diffs (test files
removed, truncated to 1500 characters each). Agreement -> category; disagreement -> "unresolved" (no human review,
project rule: fully automated). Report: per source, category shares among agreed decisions with Wilson 95% CIs,
unresolved count, Cohen's kappa; Original+S4 vs EFCS comparison.

## Decision rule (for the next step, fixed now)
- If Specification Gap is the largest agreed category for EFCS (and for S4), stronger checkers / more reasoning are not
  expected to fix the problem; the "verifiable violation only" route (abstain otherwise) is the next candidate.
- If Incorrect Interpretation is the largest, oracle improvement remains worth testing.
- If Execution Artifact or Irrelevant Difference is the largest, probe validity/targeting is the issue.

Budget ~ $1.8 (183 x 2 calls of ~5k tokens).
