# Experiment B: RELATIONAL 20-task pilot (protocol v1.0) — gate FAIL, RELATIONAL stopped

Plan: `PLAN_relational.md` (frozen before output; amendment 1 = output format only, see below).
Code: `m4/relational.py`, `m4/relational_eval.py`. Results: `results/relational_{task,relation}_level.csv`,
`results/relational_summary.json`. Spend about $0.25 (Qwen-Plus generation, Qwen-Plus + GLM-5.1 judges).

## Yields (task level; Wilson 95%)
| | tasks with any MR | MRs | Y_explicit | Y_executable (trusted, ran, applicable) | Y_useful | correct candidates wrongly rejected by trusted MRs |
|---|---|---|---|---|---|---|
| Verified (10) | 4 | 5 | 1/10 [0.02, 0.40] | 0/10 [0, 0.28] | 0/10 [0, 0.28] | 0 |
| Pro (10) | 5 | 15 | 3/10 [0.11, 0.60] | 0/10 [0, 0.28] | 0/10 [0, 0.28] | 0 |

Gate: G1 0 tasks (need >= 5), G2 0 (need >= 3), G3 0 wrong rejections. **FAIL.**
Accuracy (exploratory, unchanged by construction since no MR was trusted): Verified C0 = C1 = C2 = 0.758 on these
10; Pro 0.399 on these 10. C2 (inferred MRs allowed) also changed nothing: no executable, applicable MR
discriminated the candidates (one astropy MR was violated by all four candidates incl. a correct one).

## Why the yield is low (20 relations inspected)
- Explicit relations are rare: 6 of 20 MRs passed exact quote + both judges (Verified 1, Pro 5 in 3 tasks).
  Most "explicit" claims by the generator were judged merely plausible (e.g. bytes vs str equivalence for astropy).
- Every explicit MR failed to execute or to apply: qutebrowser import cycles / Qt SyntaxError at import (3), openlibrary
  needing a web context (1), Django settings not configured, missing internal printer names; ansible cache MRs ran but
  their precondition never held ("applicable": false on every run).
- The same environment failures that make 25% of ordinary probes invalid (Experiment A) block relational probes.

## Amendment 1 (format)
v0 replies wrote an empty RELATIONS dict before the relation functions, so all 20 tasks parsed to 0 relations.
Kept in `proposals/relational_v0_format_failure/`. Fixed by a JSON metadata block + Python block; no other change.

## Deviation
Two human reviewers were replaced by two automated judges of different model families (project rule: fully automated).

## Conclusion wording
Explicitly requirement-grounded metamorphic testing exhibits insufficient actionable coverage under the current
benchmark environments and evaluation budget. Two factors are confounded: low semantic coverage (4/20 tasks with an
explicitly supported relation) and execution infrastructure failures. This does not show that metamorphic testing is
ineffective in principle for patch selection. Branch closed.
