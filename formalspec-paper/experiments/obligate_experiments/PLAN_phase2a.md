# Phase 2A: error masking, group-level scoring and oracles, composition and bottleneck, simple adaptive fusion

Status: committed before any output (2026-11-27). Offline, zero LLM calls. Script `m4/phase2a.py` ->
`results/phase2a.{txt,json}`. Data and conventions as in `PLAN_utility_phase1.md` (units computed on the task pool,
restricted to each evaluated pool; Pro/DeepSWE on the 120 seeded 1+3 subsets). All four collections are development
data; nothing here is confirmatory. P1 items (A6-A9: single vs group predictors, group reliability predictor, combined
method, cross-repository generalization) need a separate plan after this one reports.

## Groupings of the separating units of a pool
- A0 none (each unit alone).
- A1 rejection set: identical set of rejected candidates within the pool.
- A2 output partition: identical partition of the pool's candidates by output value (accepted sets may differ).
- A3 requirement: identical probe tag (requirement id the probe was written for; PRESERVE probes form one group).
- A4 coverage (Verified dev only, where line traces exist): identical set of changed lines executed by the probe on any
  candidate of the pool.
- A5 random: for each real grouping, units of the pool regrouped at random keeping the multiset of group sizes
  (10 seeds, `f"rg-{t}-{grouping}-{i}"`).
Note, stated before results: under a fixed rule the decision depends only on the penalty vector, so masking by an A1 group
is a property of a concentrated penalty; decision outcomes alone cannot show a semantic error source. The semantic
question is tested by error enrichment (below).

## A1 experiment: masking and enrichment (Gate 1)
From the full-evidence state under R3, for each unit u and grouping g: LOO(u) = accuracy change from removing u alone;
GO(u) = change from removing u's whole group. A unit is *masked* if LOO(u) <= 0 and GO(u) > 0. Measures per collection
(task means, task bootstrap): masked rate; harmful rate (LOO > 0); the same for the matched random grouping A5; masking by
group size (1, 2, 3-4, 5+); the same counts for *correct* eliminations whose group removal lowers accuracy (masked
helpful evidence); and under R1, R4, R6 as well as R3.
Error enrichment: err(u) = u rejects at least one correct candidate of the pool. Ratio
P(err | u's group has >= 2 units) / P(err | singleton), for A1-A4 and for A5.
**Gate 1** (claim of correlated errors beyond the threshold effect) passes for a grouping if, in at least 3 of 4
collections (A4: Verified dev only), both (a) its masked rate exceeds the matched random grouping's with the task-bootstrap
95% CI of the difference above 0, and (b) its enrichment ratio exceeds the random grouping's with CI excluding equality.
If no grouping passes, the paper may report decision-level masking but not semantic error correlation.

## A2 experiment: training-free group scoring
E_G(p) = - sum over groups g of f(n_{g,p}), n_{g,p} = units of g rejecting p, with f in {linear (original), cap
(min(n,1)), log (log2(1+n)), sqrt}. Groupings A1, A2, A3. Each E_G combined with rules R1 (E-only), R3 (mean rank),
R4 (E-first), R6 (min-max 0.5/0.5): 3 groupings x 3 nonlinear f x 4 rules = 36 variants, plus the 4 linear originals.
Report accuracy, lift, normalized lift, and against the same rule's linear version: beneficial and harmful selection
changes (expected accuracy gained / lost per pool).
**Gate 3** (practical value, fixed now): reference = the single fixed rule among R1-R7 with the highest equal-weight mean
accuracy over the four collections in Phase 1 (one rule for all collections, not the per-collection B*). A variant passes
if its equal-weight mean exceeds the reference by >= 3 pp and no collection is below the reference by more than 2 pp.
Because 36 variants are compared, a pass is a development result only; it needs a fresh confirmation set.
Per-collection B* is also reported.

## A3 experiment: group-level oracles (labels; diagnostic)
G2g: keep or remove whole A1 groups (all-or-nothing), best subset under R3 (exhaustive). G2x (per-group count choice,
exact; equals per-unit subset choice for A1) from Phase 1 addendum S. G2g-out: the same with A2 groups. G4g: max of
J-only, G2g under R3, and G2g under R1. Report the share of G2x - R3 recovered by G2g, and decision units per pool
(groups vs units).

## A4 experiment: does composition change the dominant headroom? (same tasks)
Pro recomposition as in RQ3 (63 tasks with >= 3 correct and >= 3 incorrect, 20 pools per k, k in {1,2,3}; units
computed within each pool). Per k: R1-R7, B*_k (best rule at that k, post hoc), G1s, G2x, G3, G4x; H_E = G2x - R3,
H_F = G3 - B*_k, H_J = G4x - B*_k; G2x - G1s; Jaccard of pools improved over B*_k by G2x vs G3.
Pre-stated reading: composition shifts the bottleneck if H_F - H_E increases monotonically from k=1 to k=3 with the
k=3 minus k=1 difference's task-bootstrap CI above 0 and the G2x/G3 Jaccard decreasing. Otherwise the Pro/Verified
difference is attributed to task/evidence factors other than composition.

## A5 experiment: simple adaptive fusion (label-free rules + one learned rule)
F0 E-only (R1); F1 J-only (R2); F2 mean rank (R3). F3 "trust E when E and J disagree, ties by J" is identical to R4 and
is not a new baseline. F4: use E-first (R4) if J's top candidate is rejected by >= 2 distinct A1 groups, else J-first
(R5). F5: use E-first (R4) if the E-first top set is stable under leave-one-A1-group-out, else mean rank (R3).
F6: logistic regression predicting, per pool, whether R4 beats R5 (pools where they tie excluded from training), trained
leave-one-collection-out; features: E/J top agreement, E margin (top minus second E), J margin, number of A1 groups, share
of the largest group, leave-one-group-out stability, number of distinct output classes per probe (mean), pool size;
choose R4 if p >= 0.5 else R5. F7: fusion oracle G3 (diagnostic). F4-F6 are also judged by Gate 3.

## Addendum D (2026-11-27, written while the main run was in progress, before any full Phase 2A output was seen;
## exploratory diagnostics, gates unchanged). Script `phase2a_diag.py` -> `results/phase2a_diag.{txt,json}`.
- D1 controlled enrichment (A1 grouping). Mantel-Haenszel odds ratio of err(u) for units in duplicate groups vs
  singletons, stratified by (task, pool, rejection-set size within the pool, probe set generic/diff); pools weighted
  1/#pools of the task; task-bootstrap 95% CI. Variants: (i) unit level; (ii) group level (each A1 group counted once,
  err identical within a group); (iii) (ii) further stratified by PRESERVE vs other tag; (iv) on Verified, stratified also
  by natural k. Same statistics for the A2 and A3 groupings at the unit level.
- D2 A3 recovery and compression. Collection-level recovery (G2g - R3) / (G2x - R3) (already in A3) plus the median
  per-task recovery over tasks with G2x > R3; compression 1 - |groups| / |units| per collection (A1 and A2).
- D3 A4 common-baseline sensitivity. H'_E = G2x - R3, H'_F = G3 - R3, so H'_F - H'_E = G3 - G2x, per k with task
  bootstrap, the k=3 minus k=1 difference and monotonicity; also G4x - R3.
- D4 A5 feature ablation of F6 (same LOCO logistic regression, R4 vs R5): M0 pool attributes (pool size, number of
  separating units, mean output classes); M1 decision state (E/J top agreement, E margin, J margin); M2 evidence
  dependency (number of A1 groups, largest-group share, leave-one-group-out stability); M3 = M1+M2; M4 = all. Report
  accuracy on all pools, accuracy on disputed pools (R4 and R5 top sets differ), beneficial/harmful expected-accuracy mass
  vs R4, and recovery of the R4/R5 per-pool oracle: (acc - R4) / (max(R4,R5) - R4).

## Result and decision (2026-11-30; `results/phase2a_a1.*`, `results/phase2a_a2a3a4a5.*`, `results/phase2a_diag.*`)
The first full run was interrupted with the session (A1 R3 complete, rest missing); A1 and A2-A5 were rerun as two
detached processes with identical code and seeds. The R3 lines of A1 match the interrupted run exactly.
- Gate 1: FAIL for all groupings (A1 0/4, A2 0/4, A3 0/4, A4 0/1). Same-rejection-set groups mask more often than random
  groups on Pro and Verified fresh under R3 (+3.5, +8.5 pp; also under R1/R4/R6, on Verified dev too for R1/R4), but
  error enrichment is below the random grouping on every collection. D1 (Mantel-Haenszel, stratified): duplicate units
  are less often wrong on Pro (OR 0.55 [0.36, 0.90]); group level n.s.; only same-requirement on DeepSWE is enriched
  (OR 2.10 [1.09, 3.85]), not replicated elsewhere. -> decision-level masking only; no semantic error correlation claim.
- Gate 3: FAIL. Reference fixed rule R4 (equal-weight mean 0.480). Best of 36 group-scoring variants +0.34 pp
  (A1|sqrt|R4); F4 -2.4, F5 -0.9, F6 -1.0 pp; D4 ablations M0-M4 do not beat R4.
- A3: whole-group keep/remove recovers 96-100% of G2x - R3 with 59-77% fewer decision units (representational
  sufficiency under label-aware search, not a method result).
- A4 (pre-registered): (H_F - H_E) k=3 minus k=1 = +6.8 pp [+2.3, +11.2], monotone, but the G2x/G3 Jaccard does not
  decrease (0.53, 0.59, 0.50) -> "composition shifts the bottleneck" NOT supported as pre-registered. D3 common
  baseline: G3 - G2x from -5.2 to +1.5 pp, k3-k1 +6.7 [+3.6, +10.0]: a small composition dependence, exploratory.
- **Decision: No-Go for group-level evidence optimization and for the tested adaptive fusion.** No threshold is relaxed
  and no single-collection signal (DeepSWE same-requirement) is promoted. The work returns to Route A; the paper gets
  one numberless Discussion sentence pair, full results stay in the artifact.
