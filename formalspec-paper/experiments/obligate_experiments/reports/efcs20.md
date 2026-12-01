# EFCS 20-task pilot (Verified dev) — continue rule FAIL on all three conditions

Plan `PLAN_efcs.md` (frozen before output). Code `m4/efcs_select.py`, `m4/efcs.py`, `m4/efcs_eval.py`.
Result `results/efcs_summary.json`. Spend: B2 $0.27, B1 $0.35, checker $0.03.

## Stage 1: does feedback produce behavioural differences?
- B2 search (traced runs): 105 revision attempts on 58 seeds; 81 valid (mutation validity 77%); 18 of the valid
  revisions differ across candidates (mutation disagreement 22%); 18/58 seeds (31%) turned into a differing input.
- After the standard untraced rerun (base x2 stability, all candidates): B2 12 new valid differing probes on 6 tasks;
  B1 (budget-matched S4, 1.4x B2's tokens on average because a generation cannot be split) 44 on 9 tasks.
- Task-level gain B2 - B1: -0.15 [-0.40, +0.10] (20 tasks).

## Stage 2: does the new evidence improve elimination after the checker?
| | judged verdicts | helpful / harmful | correct-elimination tasks | false eliminations | accuracy (B0 0.667) |
|---|---|---|---|---|---|
| B1 | 44 | 26 / 18 | 5 | 24 | 0.554 |
| B2 | 11 | 5 / 6 | 3 | 6 | 0.588 |
Accuracy B2 - B1: +0.033 [-0.079, +0.167]. Both arms LOWER accuracy relative to B0 on these 20 tasks.

## Continue rule
(1) B2 task gain 6 > B1 9: no. (2) B2 correct-elimination 3 > B1 5: no. (3) B2 false eliminations 6 < 3: no.
**FAIL — EFCS is not scaled up.**

## Reading
- Execution feedback does convert some "reached but identical" seeds into differences (31% of seeds, vs the 17-20%
  R_diff|reach of fresh probes), but per dollar it yields fewer differing tasks than simply generating more S4 probes.
- Stage 2 is the binding failure for both arms: on the newly exposed differences the checker is near chance
  (B2 5/6, B1 26/18) and false eliminations exceed correct ones, so more differences make selection worse.
  This matches Experiment A: once differences exist, judgement (not discovery) limits ObliGate on Verified.
- 18 search-time differences shrank to 12 stable ones in the untraced rerun (nondeterminism or base instability).

---
# Corrected results after amendment 1 (isolated units) — these supersede the tables above; continue rule still FAIL

| Metric | B1 (budget-matched S4) | B2 (feedback revision) |
|---|---|---|
| Probes written / ran / valid | 764 / 654 / 577 | 105 / 89 / 82 |
| Probe validity (valid / written) | 75.5% | 78.1% |
| Valid differing probes per valid probe | 7.8% | 20.7% |
| (1) Tasks gaining a new valid differing probe | 10 | 9 |
| (2) Judged verdicts, helpful / harmful | 45: 20 / 25 | 16: 8 / 8 |
| (2) Correct-elimination tasks / false eliminations | 6 / 32 | 5 / 11 |
| (3) Accuracy, B0 = 0.667 | 0.604 | 0.621 |
| (4) Spend; differing tasks per $; correct-elimination tasks per $ | $0.347; 28.8; 17.3 | $0.271; 33.2; 18.5 |

Task gain B2 - B1 -0.05 [-0.30, +0.20]; accuracy B2 - B1 +0.017 [0.000, +0.046].
Continue rule: (1) 9 > 10 no; (2) 5 > 6 no; (3) 11 < 5 no. **No-Go.**

Reading: feedback makes each probe 2.7x more likely to expose a difference at similar validity, and is slightly more
cost-efficient, so the mechanism is real at Stage 1. Stage 2 fails for both arms: the checker is at or below chance
on the new differences (50% and 44% helpful), false eliminations exceed correct ones, and adding either arm's evidence
lowers selection accuracy below B0. More discovered differences do not become reliable correctness evidence.
