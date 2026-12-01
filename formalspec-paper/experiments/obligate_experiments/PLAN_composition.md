# Candidate correctness prevalence: same-task composition experiment (Pro) + within-benchmark stratification (Verified)
Frozen 2026-11-25 before computing. Offline, existing evidence only. Used tasks; exploratory.

## Claim under test (not a universal law)
Candidate correctness prevalence is an important determinant of the marginal utility of elimination evidence, with its
effect mediated by the current ranking and the placement of errors.

## Pro same-task composition (fixed evidence)
Tasks: Pro test 80 with >= 3 correct and >= 3 incorrect OK candidates in the balanced pool c0-7/w0-7: 63 tasks.
Evidence: existing M4 v2 (generic) and S4-Pro (diff) probe executions and v2 checker verdicts; existing review J.
Compositions k = 1, 2, 3 correct out of 4. Per task and k, 60 subsets with balanced usage: correct and incorrect lists
are shuffled once with seed "comp-{task}" and subset r takes correct[(r*k+i) mod nc], incorrect[(r*(4-k)+i) mod nw].
Within each subset E is recomputed on the subset (score()), ranks are recomputed, ties counted in expectation (select).
Selectors: F(E_union,J) (primary), E_union, F(E_generic,J), J.
Per task and k: Acc, Lift = Acc - k/4, NormalizedLift = Lift/(1-k/4) (reported alongside raw Lift).
Primary statistic: same-task Lift(1+3) - Lift(3+1), task-level paired bootstrap (10,000); also share of tasks with a
positive difference; 2+2 reported as the middle point (no monotonicity requirement).
Decision-state chain (base = generic set, added = S4 set): leader-correct rate under base, beneficial flip rate (added
evidence moves the selection from incorrect to correct), harmful flip rate (correct to incorrect), net change.
Limitation: S4 probes were generated after seeing all 16 diffs; this is a fixed-evidence controlled experiment, not the
full pipeline's causal effect.

## Verified within-benchmark stratification
Verified dev 92 and fresh 68 (four candidates each): stratify tasks by k = number of correct candidates (1, 2, 3).
Same selectors and metrics; Lift(k=1) - Lift(k=3) with a between-task bootstrap; same flip chain (base Original,
added S4).

## Decision rule (fixed now)
Supported if Lift(1+3) - Lift(3+1) > 0 with CI excluding 0 in Pro AND Lift(k=1) - Lift(k=3) > 0 in both Verified sets
(direction), and the Pro effect is not driven by few tasks (> 50% of tasks positive).
## Can composition explain the cross-benchmark gap?
Reweight Pro's per-k Lift (F(E_union,J)) to each Verified set's k-distribution and compare the predicted Lift with the
observed Verified Lift; report the share of the Pro-Verified Lift gap that the reweighting removes.

## Result (2026-11-25; `results/composition.txt`, `m4/composition.py`) — decision rule SUPPORTED, with two qualifications
Pro same-task (63 tasks x 60 balanced subsets), F(E_union,J): Acc / Lift / NormalizedLift
k=1 0.418 / +0.168 / +0.224; k=2 0.659 / +0.159 / +0.319; k=3 0.843 / +0.093 / +0.372.
Lift(1+3) - Lift(3+1): F(E_union,J) +0.075 [+0.031, +0.121], 41/63 tasks positive (E_union +0.109, F(E_generic,J)
+0.080, J +0.046, all CIs > 0). Flips (base generic -> +S4): benef/harm 0.061/0.048 (k=1), 0.076/0.035, 0.035/0.018.
Verified dev (stratified): Lift k=1 +0.231, k=2 +0.167, k=3 -0.087 (NormLift -0.348); k1-k3 +0.318 [+0.107, +0.533].
Verified fresh: Lift k=1 +0.096, k=2 -0.137, k=3 -0.009; k1-k3 +0.105 [-0.160, +0.387] (direction only).
Qualifications: (1) in Pro the raw Lift falls with prevalence but NormalizedLift RISES (0.22 -> 0.37): the Pro drop is
largely a ceiling effect, and the method stays clearly above chance at 3+1; on Verified the Lift turns negative at
high prevalence (dev k=3, fresh k=2/3), i.e. the selector picks the lone incorrect patch more often than chance.
(2) Reweighting Pro per-k Lift to the Verified k-mix predicts +0.130 (dev) / +0.124 (fresh) vs observed +0.063 /
-0.021: composition removes only 36% / 23% of the Pro-Verified gap. Composition is a real but partial factor.
