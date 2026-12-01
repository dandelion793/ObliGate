# Phase 1 utility feasibility: Tables A–F

Offline re-analysis of stored verdicts; labels used only by oracles. All oracles are diagnostic upper bounds, not deployable methods. B* = best observed non-oracle rule per collection (post hoc). Sources: `results/utility_phase1.json`, `results/utility_phase1_supp.json`; plan and addendum S in `PLAN_utility_phase1.md`.

## Table A: oracle bounds (accuracy) and headroom (pp, task-bootstrap 95% CI)

| | Pro | Verified dev | Verified fresh | DeepSWE |
|---|---|---|---|---|
| G0 frozen F(E_union,J) | 0.392 | 0.612 | 0.571 | 0.303 |
| G1 drop pure-false units | 0.451 | 0.652 | 0.636 | 0.344 |
| G1s drop units rejecting any correct | 0.604 | 0.654 | 0.662 | 0.491 |
| G2 greedy (pre-registered) | 0.631 | 0.670 | 0.685 | 0.534 |
| G2x exact subset under F | 0.648 | 0.670 | 0.685 | 0.577 |
| E-only exact subset | 0.667 | 0.703 | 0.787 | 0.642 |
| G3 per-task best of E/J/F | 0.569 | 0.737 | 0.740 | 0.552 |
| G4x joint | 0.767 | 0.817 | 0.843 | 0.753 |
| B* (rule) | 0.398 (R5) | 0.614 (R6) | 0.631 (R1) | 0.345 (R4) |
| **D = G2 − B\*** (pre-registered gate) | **+23.3** [+18.9, +28.1] | **+5.6** [+1.9, +10.1] | **+5.4** [-4.7, +15.1] | **+19.0** [+7.9, +28.6] |
| EvidenceSel G2x-R3 | +25.6 [+20.6, +31.3]; 78% tasks | +5.8 [+1.9, +10.7]; 9% tasks | +11.4 [+5.1, +18.8]; 13% tasks | +27.4 [+20.0, +34.6]; 88% tasks |
| Competitive G2x-B* | +25.1 [+20.2, +29.7]; 78% tasks | +5.6 [+1.8, +10.3]; 8% tasks | +5.4 [-4.8, +15.3]; 31% tasks | +23.2 [+12.6, +33.4]; 79% tasks |
| Fusion G3-B* | +17.1 [+13.8, +20.6]; 90% tasks | +12.3 [+7.4, +17.8]; 24% tasks | +10.9 [+5.6, +16.8]; 25% tasks | +20.7 [+16.0, +25.7]; 94% tasks |
| Joint G4x-B* | +36.9 [+31.3, +43.0]; 92% tasks | +20.3 [+13.7, +27.3]; 33% tasks | +21.2 [+13.4, +30.0]; 35% tasks | +40.8 [+32.9, +49.1]; 94% tasks |

Gate (pre-registered): equal-weight mean D = +13.3 pp -> go (8-15pp). Means over collections (equal / task-weighted): Competitive G2x-B* +14.8 / +13.4; Fusion G3-B* +15.3 / +14.4; Joint G4x-B* +29.8 / +27.9; EvidenceSel G2x-R3 +17.5 / +15.6.

## Table B: ranking rules (accuracy, union evidence)

| Rule | Pro | Verified dev | Verified fresh | DeepSWE |
|---|---|---|---|---|
| R1 E-only | 0.341 | 0.589 | 0.631 | 0.341 |
| R2 J-only | 0.350 | 0.569 | 0.509 | 0.289 |
| R3 mean-rank (frozen) | 0.392 | 0.612 | 0.571 | 0.303 |
| R4 E-first lexicographic | 0.378 | 0.606 | 0.589 | 0.345 |
| R5 J-first lexicographic | 0.398 | 0.584 | 0.567 | 0.313 |
| R6 0.5/0.5 min-max | 0.386 | 0.614 | 0.583 | 0.303 |
| R7 Copeland, ties by J | 0.378 | 0.606 | 0.589 | 0.341 |
| Random | 0.250 | 0.549 | 0.592 | 0.250 |

## Table C: break-even q* (random / leader placement)

| Collection | Rule | k=1 | k=2 | k=3 |
|---|---|---|---|---|
| Pro | R1 | 0.76 / 0.65 | 0.50 / 0.50 | <0.3 / 0.31 |
| Pro | R3 | 0.77 / 0.62 | 0.49 / 0.51 | <0.3 / 0.39 |
| Pro | R4 | 0.79 / 0.64 | 0.53 / 0.53 | <0.3 / 0.38 |
| Pro | R5 | 0.76 / 0.62 | 0.51 / 0.52 | <0.3 / 0.43 |
| Pro | R6 | 0.77 / 0.63 | 0.48 / 0.50 | <0.3 / 0.39 |
| Verified dev | R1 | 0.76 / 0.69 | 0.51 / 0.52 | <0.3 / <0.3 |
| Verified dev | R3 | 0.90 / 0.83 | 0.67 / 0.68 | <0.3 / <0.3 |
| Verified dev | R4 | 0.86 / 0.76 | 0.60 / 0.60 | <0.3 / <0.3 |
| Verified dev | R5 | 0.76 / 0.65 | 0.53 / 0.55 | <0.3 / <0.3 |
| Verified dev | R6 | 0.89 / 0.81 | 0.63 / 0.63 | <0.3 / 0.30 |
| Verified fresh | R1 | 0.83 / 0.79 | 0.53 / 0.51 | <0.3 / 0.31 |
| Verified fresh | R3 | 0.66 / 0.47 | 0.46 / 0.46 | <0.3 / 0.39 |
| Verified fresh | R4 | 0.63 / 0.47 | 0.57 / 0.53 | <0.3 / 0.36 |
| Verified fresh | R5 | 0.85 / 0.73 | 0.52 / 0.51 | 0.34 / 0.49 |
| Verified fresh | R6 | 0.65 / 0.46 | 0.56 / 0.53 | <0.3 / 0.41 |

## Table D: real-evidence replay under R3 from the J-only state (accuracy at share of units added)

| Collection | Order | 0% | 20% | 40% | 60% | 80% | 100% |
|---|---|---|---|---|---|---|---|
| Pro | random | 0.350 | 0.364 | 0.382 | 0.385 | 0.392 | 0.392 |
| Pro | leader | 0.350 | 0.370 | 0.383 | 0.391 | 0.398 | 0.392 |
| Pro | disagree | 0.350 | 0.363 | 0.379 | 0.376 | 0.385 | 0.392 |
| Pro | minority | 0.350 | 0.330 | 0.357 | 0.364 | 0.389 | 0.392 |
| Pro | oracle | 0.350 | 0.590 | 0.588 | 0.538 | 0.481 | 0.392 |
| Verified dev | random | 0.569 | 0.589 | 0.593 | 0.598 | 0.607 | 0.612 |
| Verified dev | leader | 0.569 | 0.613 | 0.604 | 0.604 | 0.616 | 0.612 |
| Verified dev | disagree | 0.569 | 0.610 | 0.593 | 0.606 | 0.602 | 0.612 |
| Verified dev | minority | 0.569 | 0.619 | 0.598 | 0.601 | 0.621 | 0.612 |
| Verified dev | oracle | 0.569 | 0.663 | 0.639 | 0.641 | 0.627 | 0.612 |
| Verified fresh | random | 0.509 | 0.548 | 0.545 | 0.571 | 0.569 | 0.571 |
| Verified fresh | leader | 0.509 | 0.552 | 0.555 | 0.547 | 0.553 | 0.571 |
| Verified fresh | disagree | 0.509 | 0.558 | 0.577 | 0.585 | 0.567 | 0.571 |
| Verified fresh | minority | 0.509 | 0.609 | 0.587 | 0.603 | 0.588 | 0.571 |
| Verified fresh | oracle | 0.509 | 0.656 | 0.615 | 0.625 | 0.610 | 0.571 |
| DeepSWE | random | 0.289 | 0.290 | 0.297 | 0.304 | 0.308 | 0.303 |
| DeepSWE | leader | 0.289 | 0.272 | 0.288 | 0.302 | 0.310 | 0.303 |
| DeepSWE | disagree | 0.289 | 0.281 | 0.286 | 0.299 | 0.306 | 0.303 |
| DeepSWE | minority | 0.289 | 0.289 | 0.300 | 0.301 | 0.314 | 0.303 |
| DeepSWE | oracle | 0.289 | 0.506 | 0.506 | 0.476 | 0.416 | 0.303 |

## Table E: utility of added evidence

Diff-targeted units added alone to generic evidence (per task; Pro/DeepSWE averaged over subsets). n / flips / mean effect per flip / P(leader correct | flip).

| Collection | Rule | correct | false | mixed |
|---|---|---|---|---|
| Pro | R1 | 235 / 71.8 / +0.27 / 0.22 | 39 / 6.2 / -0.41 / 0.48 | 132 / 45.5 / -0.25 / 0.33 |
| Pro | R3 | 235 / 47.5 / +0.31 / 0.21 | 39 / 4.4 / -0.50 / 0.60 | 132 / 29.2 / -0.26 / 0.35 |
| Pro | R4 | 235 / 41.6 / +0.38 / 0.18 | 39 / 3.4 / -0.64 / 0.65 | 132 / 32.2 / -0.37 / 0.40 |
| Pro | R6 | 235 / 45.8 / +0.32 / 0.21 | 39 / 4.2 / -0.51 / 0.60 | 132 / 29.5 / -0.30 / 0.38 |
| Verified dev | R1 | 71 / 30.0 / +0.56 / 0.23 | 44 / 18.0 / -0.43 / 0.62 | 33 / 6.0 / -0.01 / 0.51 |
| Verified dev | R3 | 71 / 8.0 / +0.54 / 0.06 | 44 / 4.0 / -0.58 / 0.79 | 33 / 4.0 / +0.17 / 0.58 |
| Verified dev | R4 | 71 / 8.0 / +0.75 / 0.00 | 44 / 4.0 / -0.58 / 0.79 | 33 / 6.0 / -0.22 / 0.72 |
| Verified dev | R6 | 71 / 8.0 / +0.54 / 0.06 | 44 / 4.0 / -0.58 / 0.79 | 33 / 6.0 / -0.11 / 0.72 |
| Verified fresh | R1 | 66 / 21.0 / +0.30 / 0.51 | 68 / 33.0 / -0.24 / 0.71 | 56 / 29.0 / -0.11 / 0.49 |
| Verified fresh | R3 | 66 / 6.0 / +0.67 / 0.08 | 68 / 1.0 / -0.25 / 1.00 | 56 / 9.0 / +0.33 / 0.33 |
| Verified fresh | R4 | 66 / 6.0 / +0.92 / 0.08 | 68 / 6.0 / -0.50 / 1.00 | 56 / 9.0 / +0.61 / 0.33 |
| Verified fresh | R6 | 66 / 6.0 / +0.92 / 0.08 | 68 / 3.0 / -0.50 / 1.00 | 56 / 9.0 / +0.54 / 0.33 |
| DeepSWE | R1 | 108 / 51.0 / +0.28 / 0.23 | 7 / 4.1 / -0.34 / 0.36 | 53 / 37.8 / -0.23 / 0.28 |
| DeepSWE | R3 | 108 / 27.9 / +0.29 / 0.17 | 7 / 2.3 / -0.68 / 0.73 | 53 / 23.8 / -0.35 / 0.45 |
| DeepSWE | R4 | 108 / 27.6 / +0.44 / 0.12 | 7 / 2.3 / -0.80 / 0.80 | 53 / 29.0 / -0.52 / 0.53 |
| DeepSWE | R6 | 108 / 28.0 / +0.30 / 0.15 | 7 / 2.2 / -0.70 / 0.74 | 53 / 27.6 / -0.39 / 0.50 |

Replay (random order) and interactions:

| Collection | redundant share | benefit / harm mass | harmful with identical sibling | complementary pairs | redundant pairs | harmful (LOO) | masked by sibling | recovery LOO / group-out |
|---|---|---|---|---|---|---|---|---|
| Pro | 87% | 0.32 / 0.28 | 67% | 0.4% | 11.9% | 2.8% | 8.3% | +0.50 / +0.57 |
| Verified dev | 87% | 0.12 / 0.08 | 76% | 0.0% | 11.2% | 1.9% | 7.1% | +0.47 / +0.67 |
| Verified fresh | 89% | 0.20 / 0.14 | 72% | 0.0% | 11.5% | 1.9% | 15.8% | +0.71 / +0.71 |
| DeepSWE | 86% | 0.29 / 0.27 | 58% | 0.5% | 6.1% | 3.5% | 5.2% | +0.49 / +0.54 |

## Table F: which tasks the oracles improve over B* (task overlap)

| Collection | G2x∩G3 Jaccard | G1s∩G2x Jaccard | only G2x | only G3 | both | neither |
|---|---|---|---|---|---|---|
| Pro | 0.81 | 0.97 | 2% | 15% | 75% | 7% |
| Verified dev | 0.12 | 1.00 | 4% | 21% | 3% | 72% |
| Verified fresh | 0.81 | 0.95 | 6% | 0% | 25% | 69% |
| DeepSWE | 0.84 | 0.96 | 0% | 15% | 79% | 6% |

## Reading (exploratory; the pre-registered gate is unchanged)
- **Approximate vs exact.** The pre-registered G2 is greedy. The exact subset oracle G2x equals it on Verified and is
  higher on Pro (+1.7 pp) and DeepSWE (+4.3 pp), so the gate value is a slight underestimate, not an overestimate.
  Complementary pairs (neither unit helps alone, both together do) are rare (0–0.5% of pairs), which is why greedy is close.
- **The fixed fusion with J limits evidence selection.** On every collection the exact E-only subset oracle exceeds G2x
  (Verified fresh 0.787 vs 0.685): the best evidence subset is worth more when J is dropped. G2 − B* therefore measures
  evidence selection under the frozen fusion, not the value of evidence utility in general.
- **Two regimes.** On the 1+3 collections almost all headroom is reliability: G1s ≈ G2x, and the tasks they improve
  coincide (Jaccard 0.96–0.97). On the natural-pool Verified collections, evidence-selection headroom is small and sparse
  (8–13% of tasks), fusion headroom (G3) is about twice as large, and on Verified dev G2x and G3 improve almost disjoint
  tasks (Jaccard 0.12); the joint oracle is ~+20 pp. In the decision table of the review: 1+3 pools = "G1 high, G2 high"
  (evidence reliability); Verified = "G2 low, G3 high, G4 higher" (adaptive fusion and its interaction with selection).
- **Correlated errors mask each other.** Only 2–3.5% of units are harmful when removed alone, but a further 5–16% are
  masked: removing them alone changes nothing, removing them with every unit of the same rejected set raises accuracy.
- **Caveats.** Oracle freedom is large on 1+3 pools (about 10 units against one correct candidate in four), so headroom
  there is a loose bound. "Tasks improved" on Pro/DeepSWE means the subset average improved, which almost always happens.
  B* is the best observed of eleven rules and differs by collection. None of this shows that the headroom is learnable
  from label-free signals; that is Phase 2a's question.
