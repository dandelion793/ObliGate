# Phase 1 (Route B feasibility): oracle utility bound, ranking-rule replay, real-evidence replay

Status: plan committed before any output (2026-11-27). Offline: zero LLM calls, zero spend. Script:
`m4/utility_phase1.py` -> `results/utility_phase1.{txt,json}`.

## Scope and status of data
- Purpose: decide whether a decision-utility-aware evidence selector (Route B) has enough recoverable accuracy to be
  worth building. Exploratory and diagnostic; nothing here is a deployable method or a confirmatory test.
- Data: the stored verdicts, reviews and labels of the four collections of the submitted paper (Pro 80, Verified dev 92,
  Verified fresh 68, DeepSWE 33), with the RQ1 conventions: evidence units computed on the task's full pool (balanced pool
  on Pro and DeepSWE, natural 4-pool on Verified), restricted to each evaluated pool; Pro and DeepSWE evaluated on the same
  120 seeded 1+3 subsets (`random.Random(f"{t}-v2")`); accuracy is expected accuracy with uniform tie-breaking.
- Once used here, **all four collections are development data for any new method**. Verified fresh and DeepSWE keep their
  status as independent checks of the frozen ObliGate only. A new method needs a new, untouched confirmation set.
- The submitted paper is not changed by this phase.

## Evidence unit
One separating verdict of one probe (generic or diff-targeted set) on one task: the set of candidates it rejects, with at
least one accepted and one rejected candidate in the task pool. E(c) = -(number of units rejecting c). Sanity check: the
sum of units reproduces E_union and the RQ1 accuracies of all six arms exactly; otherwise stop and fix.

## Exp1: oracle upper bounds (labels used; diagnostic only)
- G0 current: F(E_union, J) (mean-rank fusion).
- G1 reliability oracle: drop units that reject only correct candidates (pure false eliminations); F on the rest.
- G1s strict reliability oracle: keep only units that reject only incorrect candidates (a checker that never rejects a
  correct candidate); F on the rest.
- G2 utility oracle: start from the J-only state (no units), visit units in a random order, accept a unit iff it strictly
  raises the pool's expected accuracy under F; mean over 10 orders (seeded `f"g2-{t}-{i}"`). Also report the max over
  orders as a looser bound.
- G3 fusion oracle: per pool, best of E_union-only, J-only, F(E_union, J).
- G4 combined oracle: per pool, best of {E-only, F} x {all units, G1, G1s, G2} and J-only.
- Reference: perfect selection = 1.0; also the share of pools whose best achievable accuracy under G4 is < 1.
- Strongest non-oracle baseline B*: per collection, the maximum mean accuracy over every non-oracle rule in this plan
  (the six RQ1 arms and R4-R7 below). Taking the maximum makes the gate conservative.

### Go/no-go rule (fixed now)
D = G2 - B* per collection, in percentage points; the gate uses the unweighted mean of D over the four collections:
- D < 3 pp: no-go for a utility selector; return to Route A (empirical deepening).
- 3 <= D < 8 pp: limited room; only a cheap Exp4 feasibility check (logistic regression, leave-one-collection-out), framed
  with cost reduction, before any further investment.
- 8 <= D < 15 pp: go to Phase 2 (label-free utility predictor).
- D >= 15 pp: go, with priority.
Report D per collection; if the natural-pool collections (Verified) fall in a lower band than the 1+3 collections, the
decision is stated per pool type. G4 - B* is reported but does not drive the gate (it also selects the fusion rule per pool
with labels). Diagnostic questions: is the room mainly in evidence (G1, G1s, G2 vs G0) or in fusion (G3 vs G0)?

## Exp2: ranking-rule replay (no labels used by the rules)
Rules on (E_union, J): R1 E-only; R2 J-only; R3 mean-rank fusion (frozen); R4 E-first lexicographic (E, ties by J);
R5 J-first lexicographic (J, ties by E); R6 weighted score fusion 0.5*minmax(E) + 0.5*minmax(J) within the pool (weight
fixed, not tuned; a constant score maps to 0); R7 Copeland on head-to-head unit votes (c beats d if more units reject d and
not c than the reverse; Copeland score = wins - losses; ties by J). R7 differs from R4 only where candidates lack outputs.
For every rule: (a) accuracy per collection; (b) the Table 6 decomposition of the diff-targeted set added to the generic
set, on all four collections: each added unit alone classified as correct / false / mixed elimination, number that change
the selection, mean effect, share of selection-changing false eliminations that removed a correct leader and of
selection-changing correct eliminations that removed a wrong leader; (c) the counterfactual break-even q* (random and
leader placement, uniform leader tie-break, as `comp_reliability_x2.py`) for R1, R3, R4, R5, R6 on Pro recomposition and
the two Verified collections (R2 ignores E; R7 ~ R4).
Pre-stated reading: the paper's RQ4 claims generalize beyond mean-rank fusion if, under at least R1, R4 and R6, (i) false
eliminations that change the selection mostly remove correct leaders, (ii) correct eliminations are mostly redundant when
base accuracy is high, and (iii) q* falls with k. Otherwise the claim is restricted to mean-rank fusion.

## Exp3: real-evidence replay (labels used only for scoring)
Per pool, start from the J-only state and add all units one at a time under R3 in five orders: random (10 seeds),
leader-first (units rejecting the current leader first, recomputed each step), disagreement-first (units whose rejected
set is closest to half the pool first), minority-first (units rejecting the fewest candidates first), and oracle (largest
immediate gain first; diagnostic). Record per step: marginal accuracy change, beneficial flip (selection wrong -> right),
harmful flip (right -> wrong), redundancy (no change), and the cumulative accuracy curve against the share of units added.
Group units that share a rejected set within a task and report how often a harmful unit has an identical-partition sibling.
No decision rule depends on Exp3; it informs the feature design of Exp4.

## Not in this phase
Exp4 (utility predictor) runs only as the gate allows. Exp5-Exp10 (new tasks, new agents/models, human annotation,
regenerated evidence, Pareto) need LLM/compute budget or human effort and require a separate plan and approval.

## Result (2026-11-27; `results/utility_phase1.{txt,json}`, log `logs/utility_phase1.log`)
Sanity: unit sums reproduce E_union and all RQ1 arms on all four collections; R3 break-even reproduces Table 7.
- Gate: mean D = G2 - B* = +13.3 pp -> **go (8-15 pp)** by the rule as written. Per pool type (the plan's split rule):
  1+3 pools Pro +23.3 [+18.9, +28.1] (B* = R5), DeepSWE +19.0 [+7.9, +28.6] (B* = R4) -> >=15 pp band;
  natural pools Verified dev +5.6 [+1.9, +10.1] (B* = R6), Verified fresh +5.4 [-4.7, +15.1] (B* = R1) -> 3-8 pp band.
- Where the room is (pp over G0): G1 (drop pure false) +4.0..+6.5; G1s (drop every unit rejecting a correct candidate)
  +4.2..+21.2; G2 +5.8..+23.8; G3 (per-task fusion choice) +12.5..+24.9. G2 - G1s is only +1.6..+4.3 pp: almost all of the
  utility-oracle room is *reliability* (knowing which verdicts reject a correct candidate, incl. mixed ones), not a
  decision-state-specific utility beyond reliability. On Verified the fusion-choice room (G3) exceeds G2.
- Exp2 reading (pre-stated criteria under R1, R4, R6): (iii) q* falls with k under every rule on every collection, and
  leader targeting lowers q* at k=1 under every rule -> generalizes. (i) selection-changing false eliminations mostly remove
  a correct leader under R3-R7 everywhere (0.56-1.00) but not under E-only R1 on the 1+3 collections (Pro 0.48, DeepSWE
  0.36). (ii) correct eliminations are mostly redundant on high-base Verified under rules with J (9-11% change the
  selection) but not under R1 (42%, 32%), where E ties are frequent. -> (i), (ii) restricted to rules that combine
  evidence with a review or tie-breaker; not claimed for E-only selection.
- Exp3: under random order 86-91% of added units change nothing; 58-76% of harmful units have another unit in the same
  pool with an identical rejected set (correlated errors); best label-oracle prefixes are far above the full-evidence
  accuracy (Pro 0.59 vs 0.39), label-free orders are not consistently above the random order.

## Addendum S (2026-11-27, written after the Phase 1 results; exploratory, does not change the gate)
Script `utility_phase1_supp.py` -> `results/utility_phase1_supp.{txt,json}`. All items are post hoc diagnostics.
- S1 exact oracles. The Phase 1 G2 is a greedy approximation. Because E depends only on how many times each candidate
  is rejected, the reachable E vectors of all unit subsets can be enumerated exactly (dynamic programming over distinct
  rejected sets with their multiplicities). G2x = max accuracy of F over all subsets; G1x-E = same for E-only;
  G4x = max(J-only, G2x, G1x-E). Report greedy vs exact.
- S2 headroom decomposition, per collection with task-bootstrap 95% CI: Evidence-selection headroom G2x - R3;
  Competitive headroom G2x - B*; Fusion headroom G3 - B*; Joint headroom G4x - B*. B* is the best observed non-oracle
  rule (post hoc), not a frozen deployable strategy. Report the equal-weight mean over collections and the task-weighted
  mean, D by natural k on Verified (Pro and DeepSWE are all k = 1), and the share of tasks each oracle improves over B*.
- S3 task overlap (Table F): per task, whether G1s, G2x, G3 improve over B* (by > 1e-9); pairwise overlap (Jaccard) and
  the share of tasks improved by exactly one of G2x and G3.
- S4 interactions: from the J-only state, among pairs of separating units in a pool: complementary pairs (neither helps
  alone, both together help), and redundant pairs (both help alone, together no more than the better one). From the
  full-evidence state: for each harmful unit (removing it alone raises accuracy) and each masked unit (removing it alone
  changes nothing but removing it with all units of the same rejected set raises accuracy), report leave-one-out vs
  leave-group-out recovery.
