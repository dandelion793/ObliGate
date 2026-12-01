# Stage 2 (offline, no model calls): pool characterization, decision-critical evidence, counterfactual error injection
Frozen 2026-11-24 before computing. Data: Verified dev 92 (Original + S4, M7 J), Verified fresh 68 (v3_frozen,
Original + S4, fresh J), Pro dev 80 (M4 + S4-Pro, test J; items = the 120 seeded 1+3 subsets). Exploratory analyses;
used tasks only, so no confirmatory claim.

## (a) Candidate-pool characterization
Per item (Verified task / Pro subset), label-free features: (1) mean non-test patch size (changed lines); (2) patch
similarity = mean pairwise Jaccard of the candidates' added-line sets; (3) behavioural diversity = number of distinct
candidate behaviour signatures over all stable probes of both sets / number of candidates; (4) varying-probe share.
Offline-label descriptors (never used as inputs): (5) correct share; (6) failure observability = share of incorrect
candidates with a crash-type exception on a probe where another candidate returns a value.
Outcome: gain = F(E_union,J) accuracy - random. Report feature distributions per dataset; gain by tertiles of
behavioural diversity (pooled tertile cut-points); matched comparison: each Verified item matched to the nearest Pro
item on standardized (1)-(4) (with replacement), comparing gains. Association only.

## (b) Decision-critical evidence
Base/added as in PLAN_evidence_utility (A: Original -> +S4 on Verified dev; B: Original+S4 -> +EFCS B1 / B2).
A unit is decision-critical if adding it alone changes the selected set. Report per unit type (correct / false / mixed
elimination) the decision-critical share, and whether the base leader was correct.
Policies (all label-free except Oracle): M0 add all units; M1 add none (base); M2 add non-critical units always and a
decision-critical unit only if another added or base unit on a different probe rejects at least one of the same
candidates (corroboration); M3 as M2 but the corroboration must come from the other probe set (source independence);
Oracle: add only units whose single-unit effect is >= 0 (upper bound). Report accuracy per policy.

## (c) Counterfactual error injection
For each item, inject k = 1, 2, 4 synthetic single-candidate rejections into E (F(E,J) recomputed). Each rejection hits
an incorrect candidate with probability p (else a correct one); targeting: random candidate of the drawn kind, or
leader-targeted (the current top candidate if it is of the drawn kind, else random of that kind). 200 simulations per
item and setting; p in {0.3,...,0.9}. Report accuracy change vs p and the break-even p (change = 0) per dataset and
targeting, next to the checker's observed precision.

## Results (2026-11-25; `results/stage2_ab.txt`, `results/stage2_c.txt`, `results/stage2_pool_features.json`)
(a) Medians DV / DF / DP: patch size 15 / 43 / 118; similarity 0.195 / 0.031 / 0.092; behavioural diversity 0.25 /
0.50 / 1.00; varying share 0.000 / 0.051 / 0.225; correct share 0.50 / 0.75 / 0.25. Gain over random by diversity bin:
DP +0.13..+0.16 in every bin; DF about 0 in every bin. Matched (size, similarity, diversity, varying share): DF gain
-0.021 vs matched Pro +0.287, difference -0.308 [-0.453, -0.162]; DV -0.087 [-0.207, +0.030]. These four label-free
features do not explain the gap. (Implementation note: diversity bins use [low, mid, high) with ties at the top cut
assigned to "high", fixed before reading gains; first run had an empty "high" bin.)
(b) Decision-critical units: false eliminations that flip the selection almost always remove a correct leader
(EFCS: leader correct in 100%, mean effect -0.75/-0.83); critical correct eliminations fix a wrong leader (S4: 94%,
+0.54). Policies: S4 M0 0.612, M1 0.593, M2 0.614, M3 0.602, Oracle 0.614; B1 M0 0.604, M1 0.667, M2 0.604, Oracle
0.667; B2 M0 0.621, M1 0.667, M2 0.617, Oracle 0.671. Corroboration does not filter harmful flips (4/6 harmful B1
flips are corroborated): wrong evidence comes in correlated groups.
(c) Break-even injected precision p (probability a rejection hits an incorrect candidate): DV 0.52-0.54 random,
0.54-0.59 leader-targeted; DF 0.31-0.35 random, 0.44-0.50 leader; DP 0.80-0.82 random, 0.71-0.73 leader. The
break-even tracks the pool's incorrect share (chance hit rate: DV ~0.5, DF ~0.25-0.5, DP 0.75): what matters is lift
over chance, and on Verified, leader-targeted errors raise the bar.
