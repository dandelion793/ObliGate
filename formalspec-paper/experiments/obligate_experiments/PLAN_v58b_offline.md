# v5.8b offline analyses (committed before output, 2026-12-01; zero LLM calls; exploratory)

Script `v58b_offline.py` -> `results/v58b_offline.{txt,json}`. Conclusions of earlier plans are unchanged. After this plan
and the budget-approved cross-model experiment, the experimental scope is frozen.

## O5. Utility of a real verdict depends on the decision state
Same unit definition, rule (R3 mean-rank fusion), subsets, expected accuracy and partition-preserving random baseline as O2.
Three starting states, no unit counted twice:
- S0 (= O2): review only; add one separating unit.
- S1: review + all generic-set units in the subset; add one diff-targeted unit (ObliGate only; TestGRAD has no split).
- S2: leave-one-out from review + all units: effect of unit e = A(all) - A(all \ e); the random baseline replaces e by each
  partition-matched random verdict on the state all \ e. Both evidence sources.
Report per collection the mean observed effect, mean excess over partition chance, task-bootstrap 95% CI, and the paired
task-level difference of excess utility between states (S1 - S0 and S2 - S0, restricted to units present in both).

## O6. Joint distribution of excess helpfulness and excess utility (S0)
Per task: excess helpful share (O4 definition) and excess utility (O2 definition), tasks with both defined. Joint task
bootstrap (same resamples): means with CIs, the share of resamples in each sign quadrant, and the task-level quadrant
counts. The two quantities are on different scales; no difference between them is tested. Decision-state stratification:
excess utility for tasks whose review-only selection is above random (J-only lift > 0) vs not, with CIs and the paired
bootstrap difference between strata (unpaired tasks; difference of means).

## O7. Exact two-step break-even
Decision states of Table 7. Two injections, each choosing the kind (incorrect with probability q) independently; the target
is uniform within the kind (random placement) or the current leader if it is of that kind, else uniform within the kind
(leader placement; leader uniform among tied, recomputed after the first injection). Enumerate exactly the four kind
sequences: dA(q) = q^2 D_WW + q(1-q)(D_WC + D_CW) + (1-q)^2 D_CC, with D averaged per task then over tasks. Report
all roots of dA in [0, 1] (none, one, several), compare with the simulated values of Table 7, task-bootstrap CI of the
root when unique.

## Results (2026-12-01; `results/v58b_offline.txt`)
- O7: exact two-step roots are unique in every stratum and agree with the simulated Table 7 values to within 0.02 where
  those are inside the grid (e.g., Pro k=1 random 0.760 vs 0.77, leader 0.626 vs 0.62; Verified fresh k=1 random 0.673 vs
  0.66); out-of-grid simulated values become exact (Pro k=3 random 0.266; Verified dev k=3 random 0.166; Verified fresh
  k=3 random 0.222).
- O5 (excess utility over partition chance, ObliGate): S0 review only +1.7 / +3.5 / +8.6 / +5.1 pp (Pro / V dev / V fresh /
  DeepSWE); S2 leave-one-out from all evidence -0.5 / +1.1 / +4.1 / +1.5; paired S2 - S0 -2.2 [-5.1, +0.8], -2.4 [-7.9, +3.2],
  -4.5 [-10.8, +1.5], -3.7 [-6.3, -1.1]. S1 (diff unit after generic units) - S0 for the same units: -0.3, -0.2, +0.0, -1.6
  (all CIs include zero). TestGRAD S2 - S0: Pro +2.3 [-2.0, +6.8], V dev -5.0 [-10.7, -0.6], V fresh +4.9 [+0.0, +13.4].
- O6 (task-weighted, tasks with both quantities): excess helpful +13.6 [+6.3, +20.8] / +14.8 [+3.3, +26.0] / +11.8
  [+1.1, +22.2] / +21.7 [+13.3, +29.3]; excess utility +1.7 [-2.0, +5.3] / +3.5 [-3.9, +11.1] / +8.6 [+1.8, +15.9] / +5.1
  [+2.0, +8.4]. Strata by review-only lift: Verified dev utility +13.0 [+3.4, +22.3] where the review is above random vs
  -4.3 [-14.7, +6.1] elsewhere (difference +17.3 [+3.1, +31.4]); no detectable difference on the other three collections.

## Addendum W (post hoc, 2026-12-01): weighting of the helpful-verdict rate
O6 gives a task-weighted excess helpful share on Verified fresh of +11.8 pp, whereas `chance_helpful.py` (verdict-pooled)
gives +1.1. `v58b_weighting.py` recomputes both on identical verdicts (`results/v58b_weighting.txt`): pooled vs task-mean
+15.1 vs +13.6 (Pro), +15.8 vs +14.8 (V dev), +1.1 vs +11.8 (V fresh), +20.2 vs +21.7 (DeepSWE). On Verified fresh the five
tasks with the most verdicts hold 87 of 317 verdicts and four of them have negative excess. The verdict-pooled null on
Verified fresh is therefore driven by a few verdict-heavy tasks; at the task level, helpfulness exceeds chance on all four
collections. The apparent reverse dissociation on Verified fresh (low helpfulness, high utility) does not survive task
weighting and is not claimed. What remains: helpfulness exceeds chance on all collections, while excess utility of a
single verdict is smaller and detectable only on Verified fresh and DeepSWE; the two are related but not interchangeable.

## Addendum P (2026-12-01, written before computing): power of the frozen runs
Purpose: answer reviewer concern that "does not transfer" overstates what n=68 / n=33 can show.
Descriptive only, no new data or LLM calls. For H1 (F(E_union,J) - Random) on Verified fresh and DeepSWE,
take the existing paired task-bootstrap 95% CI from rq1_main.json, approximate SE = (hi - lo) / 3.92,
and report the minimum detectable lift at alpha=0.05 two-sided, 80% power: MDE80 = 2.80 * SE.
Also report whether each interval's upper bound lies below the Pro development gain (same metric).
Wording rule: a collection whose upper bound is below the Pro gain "rules out a Pro-sized gain";
otherwise "cannot distinguish". No verdict of H1-H3 changes.
