# Dev exploration: requirement-level adjudication of test failures (written 2026-10-28, before the adjudicator ran)

**Scope.** Development tasks only (`dev_tasks.json`, 34 tasks). `test_tasks.json` (82) is not touched until the
method is frozen and a new pre-registration (M4 v2) is written.

**Motivation (from the dev diagnosis).**
- 57% of ObliGate's obligation tests are over-strict: correct patches fail them on implementation details such as
  mock call counts, internal attributes, and guessed signatures.
- Static filtering of coupled tests gave +0.001 AUC.
- The execution-free judge J adds signal: rank fusion F(A4, J) is +0.090 over A4. This fusion is the R2E-Gym-style
  hybrid baseline, which is not novel on its own.

**Method (A8).**
- For every candidate, an LLM labels each failing scored test as VIOLATION, OVERSPECIFIED, or UNCLEAR. It sees:
  - the change request and the requirement ledger;
  - the requirement the test was written for (regression tests are marked as existing tests);
  - the test source and the failure trace;
  - in the *full* variant only, the candidate's source diff.
- OVERSPECIFIED failures are excused, i.e. counted as passes. The score is otherwise A4's `o + 0.5 r`.
- Model: qwen-plus, temperature 0. At most 12 failing tests per call.
- Code: `leakfree_v2/m4/{rerun_detail,adjudicate,dev_adjudication_eval}.py`.

**Failure traces.** The pre-registered run stored no failure traces. Dev candidates that failed ≥ 1 scored node are
re-run with `keep_detail=True`, writing `run/tasks/<iid>/detail_dev.jsonl`. Scoring uses the original outcomes in
`candidates.jsonl`; the traces only feed the adjudicator.

**Primary comparisons (fixed now).**
1. A8_adj_full − A4. Does adjudication fix the over-strict tests?
2. F(A8_adj_full, J) − F(A4, J). Does it add value beyond the plain hybrid baseline?

**Secondary.**
- The blind variant, which tells test triage apart from judging the patch.
- The lax variant, which also excuses UNCLEAR failures.

**Freeze rule.** The variant that freezes into M4 v2 must improve comparison 2 with a bootstrap CI excluding 0 on
dev. Otherwise adjudication is reported as a negative result, and the frozen method is F(A4, J).

**Budget.** About $2–3 of the $35 cap; the cap had $5.09 spent before this step.

## Result (2026-10-29, dev only; output in `dev_adjudication_result.txt`)

| Arm | Within-task AUC | 95% CI |
|---|---|---|
| A4 | 0.542 | [0.480, 0.603] |
| A8_adj_full | 0.550 | [0.490, 0.608] |
| A8_adj_blind | 0.549 | [0.491, 0.607] |
| J | 0.622 | [0.549, 0.694] |
| F(A4, J) | 0.633 | [0.548, 0.711] |
| F(A8_adj_full, J) | 0.641 | [0.556, 0.719] |

**Primary comparisons**

| Comparison | Mean | 95% CI |
|---|---|---|
| A8_adj_full − A4 | +0.008 | [−0.019, +0.042] |
| F(A8_adj_full, J) − F(A4, J) | +0.009 | [−0.009, +0.036] |

**Freeze rule not met.** Adjudication is a negative result, and the frozen candidate is F(A4, J).

**Diagnosis**
- **The adjudicator excuses too much on incorrect patches.** Of failing tests, it labels OVERSPECIFIED 65% under correct patches and 49% under incorrect ones.
- **It behaves as test triage, not patch judgment.** The full and blind variants are almost identical (paired diff +0.001). Excusing an over-strict test removes it for every candidate, so the effect is the same as dropping it. That reproduces the static-filter null (+0.001).
- **The bottleneck is too few discriminative tests, not false failures.** Only about 10% of tests discriminate between candidates.
- **Missing verdicts.** 101 of 1,597 failures got no verdict, mostly regression nodes. The causes are a key mismatch and the 12-test cap. Fixing them cannot close the gap.

**Spend.** $1.77 (full $0.98, blind $0.75, smoke tests $0.03).

**Correction (2026-11-02).** The figures quoted above and in chat as "57% over-strict, 26% weak, 10% discriminative" have no recorded script or definition and could not be reproduced. Recomputed per obligation test (`test_diagnosis_candidates.txt`): a test fails on at least one correct candidate 66.5% on dev (71.2% on test), passes on all candidates 19.0% (16.6%), and passes on all correct while failing on at least one incorrect 14.5% (10.7%). Only the recomputed figures may be cited.
