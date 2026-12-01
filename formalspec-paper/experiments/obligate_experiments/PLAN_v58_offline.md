# v5.8 offline analyses (committed before output, 2026-12-01; zero LLM calls; all exploratory)

Script `v58_offline.py` -> `results/v58_offline.{txt,json}`. Previous pre-registered conclusions are unchanged.

## O1. Checker-only vs review-only requirement effects (Qwen-Plus; Pro, 25 tasks of `PLAN_req_ablation.md`)
The requirement ablation already held probes and executions fixed and reran the checker and the review per condition
(P1 issue + official requirements, P2 issue only, P3 issue + generated). Cross-combining stored outputs separates the two
stages without new calls: E from checker condition a, J from review condition b, for a, b in {P1, P2, P3}. Report
accuracy of E alone, J alone and F(E,J) on the 120 1+3 subsets; checker-only effects F(E_a, J_P1) - F(E_P1, J_P1);
review-only effects F(E_P1, J_b) - F(E_P1, J_P1); per checker condition: separating verdicts, false-rejection share,
helpful share and its excess over the partition-preserving chance baseline (as `chance_helpful.py`); task-bootstrap CIs.
This is the Qwen half of the proposed 2x2 design on Pro (requirement level = official requirements on Pro).

## O2. Chance-adjusted decision utility of real verdicts
Every separating unit added alone to the J-only state under mean-rank fusion (as Protocol B A2), for ObliGate on the
four collections and TestGRAD on its three. For each unit, the expected effect of a random unit with the same number of
rejected candidates (B-size) and with the same output partition and number of accepted classes (B-part), by exact
enumeration. Report mean observed effect, mean random effect, excess = observed - random per unit, task-bootstrap CI.

## O3. Exact single-step break-even
For each decision state used in Table 7 (Pro recomposition 20 pools per k; Verified natural pools), one elimination:
B_s = mean accuracy gain over the incorrect candidates (eliminating one), H_s = mean loss over the correct candidates.
Random placement: q* = H/(B+H) with B and H averaged over states of a stratum (task-weighted). Leader placement: the
leader (uniform over candidates tied for first) is hit when it is of the drawn kind, otherwise a uniform candidate of
that kind; computed exactly. Compare with the two-step simulation in Table 7 and with the chance rate (4-k)/4.

## O4. Task-level relation between excess helpfulness and utility
Within each collection (ObliGate), Spearman correlation between a task's excess helpful share (partition baseline;
tasks with >= 1 separating verdict) and its accuracy change F(E,J) - J and E - Random, with task-bootstrap CI.
Descriptive; no control model is fitted with so few tasks per collection.

## Results (2026-12-01; `results/v58_offline.txt`)
- O1: cross-combination reproduces P1|P1 0.384, P2|P2 0.442, P3|P3 0.346. Checker-only effects are small
  (P2-P1 -0.8 pp [-1.9, -0.0]; P3-P1 -0.8 [-2.2, +0.2]; P3-P2 -0.0 [-0.6, +0.5]); review-only effects are large
  (P2-P1 +6.5 [-0.4, +13.8]; P3-P2 -10.1 [-18.5, -3.4]). Checker helpful share 0.680/0.655/0.629, excess over
  partition chance +18.4/+15.9/+13.6 pp, false-rejection share ~0.41 in all conditions. The loss from generated
  requirements is located in the review stage, not the checker.
- O3: with random placement the exact single-step q* is close to the chance rate (4-k)/4 on Pro (0.76/0.50/0.27) and
  Verified fresh (0.75/0.50/0.18), a mostly arithmetic effect; it departs on Verified dev (0.91/0.69/0.15). Leader
  placement departs everywhere (Pro 0.61/0.50/0.41; Verified dev 0.87/0.70/0.31; Verified fresh 0.55/0.67/0.38).
- O4: Spearman(excess helpful, F-J) +0.51 [+0.32, +0.66] Pro, +0.33 [+0.01, +0.53] Verified dev, +0.59 [+0.17, +0.69]
  Verified fresh, +0.49 [+0.17, +0.71] DeepSWE; (excess helpful, E-Random) +0.62 / +0.64 / +0.70 / +0.31 [-0.03, +0.59].
- O2 (single unit added to the J-only state, R3; excess over partition chance): ObliGate Pro +1.7 [-2.0, +5.3],
  Verified dev +3.5 [-4.0, +11.1], Verified fresh +8.6 [+1.8, +15.9], DeepSWE +5.1 [+1.9, +8.4]; TestGRAD Pro -0.6
  [-6.0, +4.7], Verified dev +12.5 [-0.6, +25.2], Verified fresh +4.8 [-8.6, +18.5]. Real verdicts are better than
  chance at the verdict level on three of four ObliGate collections, but their decision utility over chance is detectable
  only on Verified fresh and DeepSWE (ObliGate); on Pro, helpful-above-chance verdicts do not translate into utility.
