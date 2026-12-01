# PLAN v6 Phase A/B: component-action oracle and diagnostic predictability (pre-registered)

Written 2026-12-01, before any Phase A/B number was computed. Offline only. No API calls, no Docker.
Code: `leakfree_v2/m4/v6_phaseA.py`, written after this plan was frozen. Output: `obligate_experiments/results/v6_phaseA.{txt,json}`.
The paper stays frozen. It changes only after a Go decision and later experiments, or, on No-go, by one sentence in "What did not work".

## 0. Question
We know where behavioral verification loses value (observability, reliability, utility).
Can label-free signals from the current verification state tell which next verification action is worth paying for?
Two possible wins:
- **Accuracy**: a higher accuracy at the same cost.
- **Cost**: the same accuracy, within a non-inferiority margin, at lower cost.

Group scoring, adaptive fusion, EFCS, relational probes, hard-negative detection and ranking reversal are not revisited.

## 1. Units and data
- **Tasks**: the four collections of `rq1_main.COLL`, loaded with `utility_phase1.load_collection` (same pools, labels and 120 seeded 1+3 subsets on Pro and DeepSWE; natural pools on Verified).
- **Decision instance**: one pool, i.e. one subset on Pro/DeepSWE, or the natural pool on Verified. Task accuracy is the mean over that task's instances. Bootstrap resamples tasks.
- **Development data for this study**: Pro + Verified dev.
- **Secondary data**: Verified fresh + DeepSWE. These were analyzed in the paper but never used to build these policies. They are reported only and do not count toward the gate.

## 2. Actions (from the review-only state S0)
Expected accuracy is computed with uniform tie-breaking (`v2_eval.select`). Fusion is mean rank (R3, the frozen rule).

| id | action | selection score | Pro | Vdev | Vfresh | DeepSWE |
|---|---|---|---|---|---|---|
| a0 | STOP (review only) | J (Qwen) | yes | yes | yes | yes |
| a1 | + generic probes | F(E_generic, J) | yes | yes | yes | yes |
| a2 | + generic + diff-targeted probes (= frozen ObliGate) | F(E_union, J) | yes | yes | yes | yes |
| a3 | + TestGRAD tests (our reimplementation) | F(E_TG, J), TestGRAD base penalty as in `crossmethod.base_of` | yes | yes | yes (completed tasks) | no |
| a4 | swap review to GLM-5.1 chain (M8) | J_GLM | no | yes | no | no |
| a5 | GLM review + Qwen generic + diff probes | F(E_union, J_GLM) | no | yes | no | no |

Not available at zero cost, so outside Phase A:
- checker swap (only 19 cached tasks);
- leader-targeted verification (no executions exist);
- EFCS (a different base and subset protocol; already shown to lower accuracy).

An action that is unavailable for a task is excluded from that task's choice set. Oracle and fixed-action comparisons use only the actions available in that collection. "Best fixed" is chosen per collection.

## 3. Cost per action (USD per task, from recorded bills; frozen here)
Components, in cents per task (Qwen unless noted). Collection average = recorded spend / tasks.

| component | Pro | Vdev | Vfresh | DeepSWE |
|---|---|---|---|---|
| review | 2.69 | 0.35 | 0.38 | 2.77 |
| generated requirements (Verified only) | 0 | 1.60 | 1.61 | 0 |
| generic probe generation (proxy*) | 0.76 | 0.76 | 0.76 | 0.76 |
| generic checker | 1.21 | 0.07 | 0.10 | 0.21 |
| diff probe generation (proxy*, 2× generic) | 1.52 | 1.52 | 1.52 | 1.52 |
| diff checker | 0.39 | 0.08 | 0.17 | 0.31 |
| TestGRAD | 10.41 | 9.11 | 6.62 | n/a |
| GLM review + GLM requirements | n/a | 0.40 + 6.44 | n/a | n/a |

\* Probe generation spend was logged separately only for Verified dev (m5 lanes: 0.76 c/task). It is used as a proxy everywhere, with diff generation at 2× because its prompt includes the candidate diffs.

C(a0) = review + requirements; C(a1) = C(a0) + generic generation + generic checker; C(a2) = C(a1) + diff generation + diff checker; C(a3) = C(a0) + TestGRAD; C(a4) = GLM review + GLM requirements; C(a5) = C(a4) + Qwen requirements + C(a2) − C(a0).

Secondary cost: probe executions per task (Docker runs) = number of executed probes in the stored runs. It is used only as a sensitivity check of H-cost.

## 4. Phase A: action oracle with a null calibration
For collection c with task-by-action accuracy matrix A[t, a]:
- best fixed action: `F = max_a mean_t A[t, a]`;
- oracle: `O = mean_t max_a A[t, a]`;
- oracle gain: `G = O − F`.

**Null oracle.** Residuals are `r[t, a] = A[t, a] − mean_a A[t, ·] − (mean_t A[·, a] − grand mean)`. Each action's residual column is permuted independently across tasks, and the matrix is rebuilt as task mean + action mean + permuted residual, clipped to [0, 1]. Then G is recomputed. This is done 1,000 times (seed "v6-null").
- The null keeps every action's mean and residual spread but destroys any task-specific structure.
- It is conservative: independent permutation breaks the positive correlation between actions that share evidence (a1/a2), which can only raise the null maximum.
- The null applies only when the action set is identical across tasks, so it is run on each collection's restriction to its fully available actions.

**Reported per collection:** F (and which action), O, G, null median, null 95th percentile, and **excess gain** Δ = G − null median.

**Cost-aware view (descriptive):**
- the share of instances where a0 is at least as accurate as a2, i.e. where stopping loses nothing;
- the oracle's mean cost if it chooses the cheapest action that reaches max_a A[t, a].

**Phase A gate**, on development (Pro and Verified dev; Δ averaged over the two, task-weighted):
- Δ < 3 pp → no accuracy-allocation method (H-acc is not pursued);
- 3 ≤ Δ < 8 pp → small feasibility only;
- Δ ≥ 8 pp → allocation is worth exploring.

H-cost (below) is tested in every case, because it does not need oracle headroom.

## 5. Phase B: do label-free state features predict which action pays off?

### 5.1 Features (label-free, computed from the state before the decision)
- **S0 (review only):** max J; top1 − top2 margin of J; std of J; number of candidates tied at max J; pool size.
- **S1 (after generic probes; used for the a1-vs-a2 decision):**
  - number of generic probes;
  - share of probes that executed without exception on every candidate;
  - share of varying probes;
  - number of separating verdicts;
  - range of E_generic;
  - Spearman correlation of E_generic and J (0 if undefined);
  - fused top1 − top2 margin;
  - leave-one-verdict-out stability (share of units whose removal leaves the fused top set unchanged);
  - mean number of output classes per varying probe.

### 5.2 Forbidden inputs
None of these may enter any feature or policy decision. They may be used only to compute outcomes.
- k (the number of correct candidates);
- labels;
- benchmark tests and hidden tests;
- helpfulness;
- utility, excess utility;
- oracle choices;
- collection role;
- any quantity computed from labels.

A test in the code asserts that the feature functions receive no label argument.

### 5.3 Split
Leave-one-repository-out over the development tasks:
- Pro: 3 repositories, identified by organization;
- Verified dev: repositories by organization prefix;
- collections are pooled for training.

Every development task is predicted by a model that never saw its repository. Secondary: fit on all development tasks and apply once to Verified fresh and DeepSWE.

### 5.4 Policies (each fit only on training folds)
- **P-stop0(θ):** at S0, stop with a0 if the J margin ≥ θ, else take a2. θ is the largest value on the training grid (quantiles 0–100 by 5) whose training accuracy loss against always-a2 is ≤ 1 pp.
- **P-stop1(θ):** take a1. If the fused margin ≥ θ (and LOO stability ≥ 0.9), stop, else add diff probes (a2). θ is chosen the same way.
- **P-LR:** for each available non-a0 action a, a logistic model (`phase2a.fit_lr`, l2 = 1, S0 features) predicts P(A(a) > A(a0)) per instance. Take the action with the highest predicted P(improve) if it exceeds 0.5, otherwise a0. Only Pro/Vdev-common actions a0–a3 are used.

Baselines, all on the same held-out tasks:
- always-a0, always-a1, always-a2 (frozen ObliGate), always-a3;
- best fixed action chosen on the training folds;
- **random allocation at matched cost**: each instance stops (a0) with the policy's stop rate, otherwise takes a2; 1,000 draws;
- the label-aware oracle (upper bound).

### 5.5 Primary hypotheses (Holm over the two)
- **H-acc:** a policy beats the best fixed action by ≥ 3 pp on held-out development tasks, with the 95% CI lower bound > 0. Tested only if the Phase A gate is ≥ 3 pp.
- **H-cost** (primary win condition), for P-stop0 or P-stop1, all on held-out development tasks:
  1. mean USD cost ≥ 30% below always-a2;
  2. non-inferior to always-a2: the lower bound of the 95% CI of (policy − always-a2) > −2 pp. **The margin is 2 pp, fixed here.**
  3. better than random allocation at matched cost: the 95% CI lower bound of (policy − random) > 0.

  Condition 3 excludes the trivial case where stopping anywhere is harmless because verification adds nothing.

Statistics: task bootstrap, 10,000 resamples, seed "v6".

## 6. Go / No-go
- **Go** (request budget for the A3 checker run, Exp1 cross-model and Exp2 independent confirmation; estimated $200–450 at GLM/Sonnet level): Phase A Δ ≥ 3 pp with H-acc passing, or H-cost passing. In addition, the secondary collections must not reverse the direction (point estimate of the same sign).
- **No-go:** otherwise. The paper keeps its empirical framing, and "What did not work" gains one sentence reporting this result.

## 7. Allowed adjustments
- Bug fixes that do not depend on outcomes.
- A crash check on 3 tasks with `--quick` (not reported).
- Any other change is logged under "Deviations" below with its reason, before the full run.

## Deviations
- D1 (2026-12-01, before any run): §5.4 says θ is the *largest* grid value whose training loss ≤ 1 pp. Since a policy stops when margin ≥ θ, the largest θ stops least, which contradicts the stated purpose of saving cost. It was a wording error: θ is the **smallest** grid value (the most stopping) whose training accuracy loss against always-a2 is ≤ 1 pp. The same applies to P-stop1.
- D2 (2026-12-01, before any run): "random allocation at matched cost" is computed as its exact expectation per instance, p·A(a0) + (1−p)·A(a2), with p the policy's held-out stop rate. This replaces the average over 1,000 random draws; the expectation is identical and has no simulation noise.
- D3 (2026-12-01, before any run): for H-acc and H-cost, Holm uses one-sided task-bootstrap p-values. H-cost is an intersection-union test: its p is the maximum of the non-inferiority p and the superiority-over-random p. Its cost condition is checked on the point estimate.

## Results (2026-12-01, full run; `results/v6_phaseA.txt`)
- **Phase A.** On every development collection the oracle gain is below the null median (Pro −1.9 pp, Verified dev −2.4 pp). The task-weighted excess is −2.2 pp, below the 3 pp gate, so H-acc is not pursued. Secondary collections: Verified fresh −0.6, DeepSWE +1.2. Stopping at review only (a0) loses nothing on 76–87% of instances, but the label-free signals do not identify which instances those are (below).
- **Phase B** (leave-one-repository-out, 172 development tasks):
  - P-stop0 saves 6% of the cost and is 1.6 pp below always-a2, CI [−3.4, −0.1]. It is not non-inferior (p = 0.29) and not better than random stopping at the same rate.
  - P-stop1 saves 21% (below the 30% cost condition) at −1.0 pp [−2.7, +0.6] against always-a2. It is not better than random (+0.2 [−0.5, +1.0]).
  - P-LR is 4.3 pp below the best fixed action.
  - Holm: H-cost fails, H-acc fails.
- **Secondary** (reported only): P-stop1 on Verified fresh and DeepSWE saves 24% and 18% at +1.5 and +1.4 pp against always-a2, and beats random stopping at the same rate by +1.9 [−0.2, +4.3] and +1.8 [+0.1, +3.7]. These collections were not used for the decision, and the development result does not support it.
- **Decision: NO-GO.** Per §6, the paper keeps its empirical framing and "What did not work" gains one sentence. No budget is requested.
- **Novelty check** (parallel): adaptive verification and stopping for SWE agents is already active, e.g. EET (arXiv 2601.05777, early termination with 31.8% average cost saving), SWE-Verifier (arXiv 2610.30284, selective verification), and SPLIT (arXiv 2610.23255, budget allocation under imperfect verifiers). A stop rule would therefore not have been a novel method contribution in any case.
