# Checker error attribution — result: classification NOT reliable (kappa 0.12); decision rule not applied

Plan `PLAN_attribution.md` (frozen before output). Code `m4/attribution.py`. Output `audits/attribution/`.
183 wrong decisions (Original 63, S4 77, EFCS B2 11, EFCS B1 32). Spend about $1.

## Agreement
Raw agreement 53.6%, Cohen's kappa 0.118. Qwen-Plus put 159/183 (87%) into Incorrect Interpretation; GLM-5.1 97/183
(53%). The "agreed" set (98) is therefore mostly Qwen's default label: agreed shares are Incorrect Interpretation
86% (Original+S4) and 100% (EFCS), Specification Gap 0%. These agreed shares are not interpretable.

## Marginals (decisions)
| Source | n | Qwen: ExecArt / Irrel / SpecGap / Interp / Other | GLM: ExecArt / Irrel / SpecGap / Interp |
|---|---|---|---|
| Original | 63 | 3 / 0 / 0 / 55 / 5 | 8 / 12 / 4 / 39 |
| S4 | 77 | 7 / 4 / 1 / 63 / 2 | 11 / 17 / 17 / 32 |
| EFCS B2 | 11 | 0 / 0 / 0 / 11 / 0 | 1 / 3 / 1 / 6 |
| EFCS B1 | 32 | 0 / 0 / 0 / 30 / 2 | 6 / 3 / 3 / 20 |

## Why it failed (design flaw, found after the run)
The classifier was told the decision was wrong and which candidates are correct. With the answer in view, "the request
determines it and the checker misread it" is always easy to rationalise (hindsight bias), so the label leaks into the
category. A label-blind design is needed: first ask, without labels, whether the request determines which result is
right (and which), then compare with the hidden-test labels.
