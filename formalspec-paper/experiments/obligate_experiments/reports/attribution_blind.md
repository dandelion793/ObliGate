# Label-blind checker error attribution — kappa 0.32 < 0.4: INCONCLUSIVE by the frozen rule; both classifiers lean the same way

Plan `PLAN_attribution_blind.md` (frozen before output). Code `m4/attribution_blind.py`. Output `audits/attribution_blind/`.
183/183 decisions classified by both Qwen-Plus and GLM-5.1 (label-blind). Spend about $0.9 (0.84M prompt, 0.08M completion tokens).

Raw agreement 65%, Cohen's kappa 0.322 (label-shown design: 0.118). Agreed 119/183.

| Group | n | agreed | Spec-Test Conflict | Incorrect Interpretation | Spec Gap | Artifact | Irrelevant |
|---|---|---|---|---|---|---|---|
| Original | 63 | 45 | 40 | 3 | 0 | 1 | 0 |
| S4 | 77 | 50 | 44 | 6 | 0 | 0 | 0 |
| EFCS B2 | 11 | 5 | 3 | 2 | 0 | 0 | 0 |
| EFCS B1 | 32 | 19 | 14 | 5 | 0 | 0 | 0 |
| All | 183 | 119 | 101 (85%) | 16 (13%) | 0 | 1 | 0 |

Marginals (all 183): Qwen Conflict 110, Interpretation 23, Gap 16, Artifact 6, unparsed 28; GLM Conflict 138,
Interpretation 40, Gap 0, Artifact 1. "Determined" rate: Qwen 73%, GLM 97%.

Reading (descriptive; not a decision under the frozen rule):
- In most wrong decisions, two independent label-blind models, reading only the issue, accept the same result the
  checker accepted and the hidden tests reject. The error is therefore rarely idiosyncratic checker reasoning
  (Incorrect Interpretation 13% of agreed); the issue text, as read by LLMs, points to behaviour that the hidden tests
  do not reward. Under our categories this is the oracle/information side (Spec-Test Conflict), not checker skill.
- Caveats: Qwen-Plus is also the checker model (correlated errors); GLM claims "determined" on 97% of cases
  (overconfident), so "Specification Gap" is likely under-detected; kappa is low; no human review.
- The share of conflicts is similar across Original, S4 and EFCS, so newer probe generators do not change the error type.
