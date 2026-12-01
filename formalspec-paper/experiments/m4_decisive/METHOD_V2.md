# ObliGate v2: budgeted acquisition of requirement-grounded evidence (design draft, 2026-10-29)

**Research question.** How can a software engineering agent acquire trustworthy evidence for patch selection under a
limited verification budget?

**Contrast with prior work.**
- TestGRAD and S\* optimise the *behavioural discrimination* of tests.
- ObliGate optimises the *efficiency of acquiring trusted correctness evidence*.
- When no reliable ground exists, ObliGate abstains or keeps searching instead of forcing a verdict.

## Formulation

**Candidates and behaviour clusters.**
- Candidates P = {p1..pk}.
- Probe inputs x run on every candidate and on the base commit. Candidates with identical observed behaviour on all probes so far form one cluster.

**Evidence item** e = (x, o, y\*, conf), where:
- x is the probe input;
- o is the requirement-ledger obligation it exercises;
- y\* is the expected behaviour, or ABSTAIN;
- conf is the oracle's reliability.

y\* has two sources:
- **Requirement-derived.** The oracle reads the requirement text and interface *without seeing any candidate output*. It abstains when the requirement does not determine the behaviour.
- **Preservation.** For behaviour no obligation asks to change, y\* is the base commit's output.

Only non-abstaining items are *trusted evidence*. Each one is traceable to a requirement ID.

**Belief over clusters.**
- The prior comes from cheap signals: the execution-free judge J and the obligation tests A4. Both are calibrated on dev only.
- Each trusted item updates the belief by likelihood: (1 − ε_o) if a cluster's output matches y\*, ε_o otherwise. Here ε_o is the oracle error rate, estimated on dev and then frozen.

**Acquisition (where the budget goes).**
- The next query is a (probe, obligation) pair, chosen to maximise *expected reduction in P(selected patch is wrong)* per unit cost. That is the value of information for the decision, not for discrimination.
- Oracle uncertainty enters the calculation in two ways:
  - a query likely to ABSTAIN has low value;
  - a split that cannot change the current top cluster has zero value.

**Stopping and output.**
- **Accept** the top cluster when P(top correct) ≥ τ.
- **Stop** when the budget is exhausted or no query has positive value.
- The output is the selected patch, a confidence, and its evidence chain. Low confidence means "unverified, defer", which is the abstention.

## Metrics

- **Selection.** Best-of-k accuracy (k = 4 hard pool; k = 16), within-task AUC from the posterior.
- **Trustworthiness.**
  - *Evidence precision*: the share of trusted items whose verdict on a candidate agrees with its SWEPatchTest label.
  - Calibration of the final confidence (ECE).
  - Risk–coverage curve: accuracy on the tasks where the method does not abstain.
- **Efficiency.** Selection quality against tokens and container executions. Compare at equal budget.

## Baselines and ablations

- F(A4, J): current best, 0.633 dev AUC (R2E-Gym-style).
- J alone.
- Agentless n40.
- **B-diff-checker (TestGRAD/S\*-lite):** same probes; an LLM sees the observed outputs and picks.
- **B-consensus (CodeT-style):** largest cluster wins.
- Ablations:
  - forced-verdict oracle (no abstention);
  - oracle that sees outputs (not blind);
  - random or uniform acquisition instead of value of information;
  - no preservation evidence.

## Staged dev plan with gates (dev_tasks only; test_tasks untouched)

- **Stage A: probe inventory.**
  - What: generate probes per task from the interface and requirements; run them on 16 candidates and base.
  - Measure: *separability*, the share of tasks where some probe puts all correct candidates in a different cluster from at least one incorrect candidate.
  - **Gate A:** separability ≥ 40% of tasks; otherwise, no oracle can help and we stop.
  - Secondary (added 2026-10-31, before the full run): share of incorrect candidates caught by strict probes. The gate alone is lenient, because one incidental difference in one incorrect candidate meets it. `auc_ideal` is a label-selected ceiling, not a method estimate.
  - Cost: about $1, 2–3 h Docker.
- **Stage B: oracle.**
  - What: blind requirement-derived y\* with abstention on each disagreement.
  - Measure: evidence precision and abstention rate.
  - **Gate B:** precision ≥ 0.8 at ≥ 30% non-abstention, and precision above B-diff-checker's implied evidence.
  - Cost: about $1–2.
- **Stage C: acquisition, offline simulation.**
  - What: all evidence from A and B is precomputed, so budgets and orders are simulated at no extra cost.
  - Measure: quality–budget curves for VoI against random, uniform, and B-diff-checker at matched cost.
- **Freeze rule.** At matched budget, ObliGate v2 must beat both F(A4, J) and B-diff-checker on dev, with CI excluding 0. Only then is M4 v2 pre-registered and run once on the 82 test tasks.

## Stage A result (2026-10-31; output in `stage_a_result.txt`)

- **Gate A: PASS.** 22 of 34 dev tasks are strict-separable (65%, threshold 40%).
- Mean share of incorrect candidates caught by strict probes: 0.43. Mean pair coverage: 0.62. Tasks with any varying probe: 25 of 34.
- `auc_ideal` is 0.715 [0.651, 0.781], which is close to 0.5 + 0.5 × 0.43 by construction. It is a label-selected ceiling on *these* probes.
- `b4_ideal` 0.202 against random 0.110. `auc_consensus` 0.583, `b4_consensus` 0.137.
- **Probe quality is uneven, so these numbers are lower bounds.** Examples: `ansible-748f53` has 19 of 20 probes failing in setup with KeyError; `ansible-e22e10` has probes returning hard-coded values without calling the patched code. Probe repair is deferred; the gate passed without it.
- Spend: $0.23 for probes; total $7.10 of $35.

## Stage B specification (fixed 2026-10-31, before any oracle output)

**Queries.** One query per stable varying probe on dev tasks. Choosing *which* probes to query uses candidate outputs; the oracle's *answer* does not.

**Requirement oracle (blind).**
- It sees the change request, the ledger, the probe source, and the base-commit observation. It never sees a candidate's output.
- It returns either "not determined" or a boolean expression over `v` (returned value) and `exc` (exception type or None), plus the requirement ID it rests on. The expression may constrain only what the requirement determines.
- 3 independent samples (qwen-plus, temperature 0.5).
- **Trusted verdict on a candidate:** all 3 samples are determined and give the same truth value. Otherwise that (probe, candidate) abstains.
- Expressions are evaluated by a whitelisted AST evaluator. An expression that errors on an observation counts as false for that sample.

**Preservation oracle.** For PRESERVE-tagged probes with a non-exception base observation, y\* is the base observation (exact match). No LLM call.

**B-diff-checker baseline.** Same probes. One LLM call sees the requirement and the anonymised distinct outputs, and must name the acceptable outputs (no abstention).

**Metrics (balanced pool).**
- Passing a probe does not show a patch is correct, so evidence is scored on *rejections* only.
- **Rejection precision** = P(candidate is incorrect | rejected). Base rate is 0.5. Reported as the mean over tasks with a rejection, and pooled, per source.
- **Answer rate** = share of queried probes with a trusted verdict on at least one candidate.
- **Task coverage** = share of tasks with at least one trusted rejection.
- A probe that rejects every candidate or none is uninformative and is excluded from rejections.

**Gate B.** Rejection precision ≥ 0.8, answer rate ≥ 30%, and precision above B-diff-checker's on the same probes. Stage C runs only if this holds.

## Stage B result (2026-10-31; output in `stage_b_result.txt`)

| Source | Queried | Answer rate | Rejections | Pooled precision | Task-mean precision | Task coverage |
|---|---|---|---|---|---|---|
| Requirement, blind (unanimous) | 224 | 65% | 528 | 0.799 [0.736, 0.859] | 0.812 | 24/34 |
| Requirement, forced majority | 224 | 75% | 657 | 0.761 | 0.801 | 24/34 |
| Preservation | 27 | 100% | 68 | 0.706 | 0.711 | 9/34 |
| Checker (sees outputs) | 224 | 100% | 1056 | 0.758 [0.694, 0.826] | 0.787 | 25/34 |

| Arm | AUC / Best-of-4 | 95% CI |
|---|---|---|
| F(E_req+pres, J) | AUC 0.697 | [0.621, 0.766] |
| F(E_checker+pres, J) | AUC 0.713 | [0.636, 0.785] |
| F(A4, J) | AUC 0.633 | [0.548, 0.711] |
| E_req+pres alone | AUC 0.622 | [0.548, 0.697] |
| E_checker+pres alone | AUC 0.656 | [0.583, 0.728] |
| E_req+pres | Best-of-4 0.167 | [0.132, 0.206] |
| E_checker+pres | Best-of-4 0.197 | [0.160, 0.236] |
| A4 | Best-of-4 0.138 | [0.106, 0.173] |

Paired differences:
- F(E_req+pres, J) − F(A4, J): +0.064 [+0.014, +0.120]
- F(E_req+pres, J) − F(E_checker+pres, J): −0.016 [−0.043, +0.008]
- E_req+pres − E_checker+pres: −0.034 [−0.070, −0.001]
- E_req+pres − E_forced+pres: +0.003 [−0.008, +0.014]
- Precision, requirement − checker: pooled +0.040 [+0.003, +0.077]; task-mean CI [−0.010, +0.049]

Rejection overlap (precision): both 0.809 (517); checker only 0.709 (539); requirement only 0.364 (11).

**Gate B is borderline, not cleanly passed.**
- Precision ≥ 0.8: pooled 0.799 misses, task-mean 0.812 meets. The spec did not say which one the gate uses, and this was not resolved after the fact.
- Answer rate ≥ 30%: met.
- Precision above checker: met on the point estimate; the pooled CI excludes 0, the task-mean CI does not.

**Findings.**
- Probe evidence is the real gain: fusion rises by +0.06 to +0.08 over F(A4, J).
- The blind oracle finds almost nothing the checker misses. It acts as a stricter filter on the checker's rejections, trading half the recall for +0.04 precision, which lowers ranking quality. Checker-only rejections (0.709) are still well above the 0.5 base rate.
- Abstention by unanimity gives no ranking gain over forced majority.
- So C2′ (requirement-grounded blind oracle beats a checker) is **not supported** on dev.

**Caveats.** 32 of 34 dev tasks are ansible, and dev has now been used for several method variants. Fused Best-of-4 is unavailable because J was not run on w8–w13. Spend: $0.67; total $7.77 of $35.

**Status.** Stopped at Gate B pending the user's decision on positioning.

**Correction (2026-10-31).** `oracle_eval.py` treated hard-pool outputs from w8–w13, which the checker never saw, as rejections. This inflated checker Best-of-4 in the Stage B table above (0.197). Those candidates now abstain; `stage_b_result.txt` holds the corrected numbers. AUC and precision use the balanced pool and are unaffected.

## Stage C specification (fixed 2026-10-31, before any simulation; user decision on the same day)

**Repositioning (user).** Evidence source = probes + checker (plus free preservation evidence). The claim that a requirement-grounded blind oracle beats a checker is dropped on the dev evidence. Blind verdicts survive only as a secondary confidence-tier arm. Gate B stays recorded as borderline.

**Selection instances.** For each dev task, 120 seeded subsets of 1 correct + 3 incorrect candidates from the balanced pool (base accuracy 0.25). All have J and checker verdicts, so no LLM spend.
- Limitation: the checker saw outputs from all 16 candidates, not only the subset's.

**Belief.** Per subset, log w_c = α z(J) + β z(A4) + free preservation evidence + queried evidence, normalised over the subset.
- A reject multiplies w_c by r_c/r_w; a pass by (1 − r_c)/(1 − r_w). r_c and r_w are reject rates on correct and incorrect candidates over informative probes, per source.
- α, β, r_c, r_w are cross-fitted: 5 task folds, never fitted on the task being scored.

**Budget.** One query = one checker call on one probe (about 1.7k tokens). Probe execution is a fixed cost.

**Policies.**
- **VoI:** query the probe with the highest expected gain in max posterior, assuming the group holding the true candidate is accepted. Stop when no probe has positive value.
- **Random:** random order among probes that differ within the subset (mean of 5 seeds).
- **Max-split:** probe with the most balanced split first.
- Reference: rank-fusion F(A4, J) selection (no queries).

**Primary metric.** Selection accuracy, averaged over budgets {1, 2, 3, 5} (area under the budget curve, AUBC). Task-level bootstrap.

**Gate C (all required).**
1. VoI − Random AUBC > 0 with CI excluding 0.
2. VoI at budget 5 − F(A4, J) > 0 with CI excluding 0.

**Secondary.** Risk–coverage at τ ∈ {0.6, 0.7, 0.8, 0.9}, ECE of the final posterior, tier arm (checker reject also rejected by blind gets its own rates, at 4× query cost, full budget only).

**Freeze rule, replacing the earlier one.** If Gate C passes, freeze the method and write the M4 v2 pre-registration for the 82 test tasks. The user reviews it before any test-set run.

## Stage C result (2026-10-31; output in `stage_c_result.txt`, code `leakfree_v2/m4/stage_c.py`)

Selection accuracy on 1-correct + 3-incorrect subsets (base 0.25):

| Arm | Accuracy | 95% CI |
|---|---|---|
| F(A4, J), no queries | 0.401 | [0.317, 0.486] |
| Belief prior, 0 queries | 0.369 | [0.283, 0.460] |
| VoI at 1 / 2 / 3 / 5 queries | 0.447 / 0.484 / 0.506 / 0.514 | at 5: [0.411, 0.622] |
| Random at 1 / 2 / 3 / 5 | 0.435 / 0.466 / 0.478 / 0.496 | at 5: [0.400, 0.596] |
| Max-split at 1 / 2 / 3 / 5 | 0.432 / 0.457 / 0.460 / 0.490 | at 5: [0.394, 0.593] |
| All differing probes queried | 0.511 | [0.405, 0.620] |

**Gate C: FAIL (both conditions were required).**
1. VoI − Random AUBC: +0.019 [−0.003, +0.042]. Fails.
2. VoI at 5 − F(A4, J): +0.113 [+0.036, +0.191]. Passes.

**Secondary.**
- VoI − Max-split AUBC: +0.028 [+0.001, +0.057].
- Tier − VoI at full budget: −0.007 [−0.049, +0.035]. The confidence tier adds nothing, at 4× query cost.
- Risk–coverage: τ 0.6: coverage 0.44, accuracy 0.602. τ 0.7: 0.30, 0.702. τ 0.8: 0.20, 0.744. τ 0.9: 0.13, 0.784.
- ECE 0.077, but the top bin is overconfident (confidence 0.97, accuracy 0.78).

**Diagnosis.** A subset has only 4.6 differing probes on average, so querying all of them is already cheap (about 8k tokens). VoI uses 4.5 of them. There is little budget to allocate at k = 4, so acquisition order has little room to matter. Checker evidence itself remains the gain.

**Status.** Freeze rule not met. No M4 v2 pre-registration written. Stopped pending the user's decision.

**Correction (2026-11-02).** The Stage B text gives the rejection base rate as 0.5. The actual incorrect share of the dev balanced pool is 0.604 (`experiments/m4_contract/dev_result.txt`), because many tasks have fewer than eight correct candidates.
