# Composition x reliability x decision state: counterfactual model — frozen 2026-11-25 before computing (offline)
Items: Pro same-task subsets (63 tasks, 20 balanced subsets per task and k = 1, 2, 3; composition design), evidence
fixed (E_union, J, F(E_union,J)). Inject m = 2 single-candidate rejections; each hits an incorrect candidate with
probability q in {0.3,...,0.9}; placement r: random candidate of the drawn kind, or leader-targeted (current top if of
the drawn kind). 30 simulations per item. Output: Delta accuracy grid over (k, q, r), beneficial and harmful flip
rates, break-even q per (k, r).
Prediction fixed now: if the break-even tracks the incorrect share (chance hit rate (4-k)/4), break-even q decreases
as k increases (k=1 highest); leader-targeting raises the harmful-flip rate most when the leader is usually correct
(high k). Reported whether or not the prediction holds.

## Result (2026-11-25; `results/comp_reliability.{txt,json}`, `m4/comp_reliability.py`) — prediction HOLDS
(The script printed "DOES NOT HOLD" because a break-even below the grid (k=3 random: Delta acc already +0.014 at q=0.3)
was stored as missing; with "< 0.3" read as below the grid, both orderings hold. The saved JSON rows are unchanged.)
Break-even q (probability an injected rejection hits an incorrect candidate), m = 2 rejections:
| k (correct of 4) | base acc | incorrect share | random placement | leader-targeted |
|---|---|---|---|---|
| 1 | 0.421 | 0.75 | 0.77 | 0.66 |
| 2 | 0.660 | 0.50 | 0.49 | 0.56 |
| 3 | 0.845 | 0.25 | < 0.30 | 0.43 |
Harmful-flip rate at q = 0.5 (random / leader): k=1 0.123 / 0.113; k=2 0.058 / 0.093; k=3 0.018 / 0.042.
Reading: the break-even falls with prevalence and sits near the chance hit rate under random placement; leader
targeting LOWERS the bar when the leader is usually wrong (k=1) and RAISES it when the leader is usually correct
(k=2, 3), roughly doubling harmful flips at k=3. Prevalence, reliability and decision state interact as hypothesised.

## Cross-data replication (frozen 2026-11-25 before computing)
Same injection model (m = 2, q grid 0.3..0.9, random vs leader placement) on Verified dev 92 and fresh 68 stratified by
k (correct of 4; each task's own pool, 200 simulations per task), and on Pro recompositions (63 tasks x 20 subsets,
30 simulations) for reference. Per task a Delta-accuracy curve is computed; the break-even q is read from the
task-mean curve and its 95% CI from a task bootstrap (2,000). A break-even outside the grid is reported as "< 0.3" or
"> 0.9", never imputed. Per stratum the number of tasks is reported.
Expected direction (from the Pro result): break-even decreases with k under random placement; leader targeting raises
the break-even relative to random placement at k = 2, 3 and lowers it at k = 1.

### Cross-data replication result (2026-11-25; `results/comp_reliability_x.{txt,json}`, `m4/comp_reliability_x.py`)
Break-even q from the task-mean curve [task-bootstrap 95% CI]; random / leader placement:
| source | k=1 | k=2 | k=3 |
|---|---|---|---|
| Verified dev (n 26/22/44) | 0.90 [0.83,>0.9] / 0.88 [0.76,>0.9] | 0.67 [0.55,0.80] / 0.72 [0.60,0.84] | <0.3 / <0.3 (dAcc@0.5 +0.118 / +0.088) |
| Verified fresh (n 13/17/38) | 0.66 [<0.3,0.87] / 0.49 [<0.3,0.76] | 0.46 [<0.3,0.59] / 0.52 [0.32,0.65] | <0.3 / 0.39 [<0.3,0.56] |
| Pro recomposition (n 63) | 0.77 [0.72,0.82] / 0.67 [0.61,0.72] | 0.49 [0.44,0.54] / 0.56 [0.51,0.61] | <0.3 / 0.42 [0.38,0.47] |
Direction replicates: break-even falls with k in all three sources; leader targeting lowers it at k=1 (fresh, Pro;
dev about equal) and raises it at k=2 (all three) and k=3 (fresh, Pro; dev both below the grid, but leader gives the
smaller gain at q=0.5). Verified strata are small (13-44 tasks) and their CIs are wide.

## Amendment (2026-11-26): leader tie-break fix (analysis bug, no new LLM calls)
`comp_reliability_x.py` picked the leader for leader placement with `max(F, key=F.get)`, which returns the first key on a tie.
Candidate ids sort correct-first (`c*`, `w*`), so a tied top was always treated as a correct leader. The initial fused top
is tied in 41/92 Verified dev states (22 with mixed labels) and 21/68 Verified fresh states (11 mixed).
`comp_reliability_x2.py` draws the leader uniformly among tied top candidates, as the selector breaks ties; if the leader
is not of the drawn kind, the target is uniform among candidates of that kind (unchanged). Random placement is unchanged
(identical rng stream; identical values). Leader-placement break-even values drop by 0.00–0.05 (e.g., Pro k=1 0.67 -> 0.62,
k=3 0.42 -> 0.39); the k=1 (lower) and k=3 (higher) directions are unchanged, and at k=2 the two placements are now close.
The paper uses `results/comp_reliability_x2.json`; v1 results are kept.
