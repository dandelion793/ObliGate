# Cross-model component swap, feasibility cohort (committed before any call, 2026-12-01)

User approval 2026-12-01 ("批准") of the cross-model experiment. Chosen within that approval at the smallest scale:
feasibility cohort of 10 Pro + 10 Verified fresh tasks, second model GLM-5.1 (different family; price used in M8,
$1.40 / $4.40 per M prompt / completion tokens), thinking off as for the M8 checker and review. Hard stop: per-process
LLM_CAP_USD summing to $5.00 (checker processes 4 x $0.60, review processes 2 x $1.30). Exploratory, not confirmatory;
no conclusion about model generality is drawn from 20 tasks. Experiments are frozen after this run.

## Fixed
Candidates, probes, executions, requirement inputs (Pro: given; Verified fresh: the generated lists used in the frozen
run), prompts and code (`m4/oracle.py --checker-only`, `m4/llm_judge.py`, via `m4/verified_main.py` on Verified). Only
the model changes. Outputs go to `xmodel/` only; spend files go to shadow run directories (symlinks), so no existing file
is modified.

## Tasks (seeded, before any output)
Pro: `random.Random("xmodel-pro").sample` of 10 among the frozen Pro tasks with >= 1 Qwen checker verdict (generic or
diff). Verified fresh: `random.Random("xmodel-vf").sample` of 10 among the 68 fresh tasks with >= 1 Qwen checker verdict.
Lists in `xmodel/tasks_pro.json`, `xmodel/tasks_vf.json`.

## Arms
M0 Qwen checker + Qwen review (existing outputs); M1 GLM checker + Qwen review; M2 Qwen checker + GLM review;
M3 GLM checker + GLM review (offline from M1 and M2 outputs).

## Measures (per collection and pooled; task bootstrap 95% CI; tasks complete in all arms only, no default scores)
Accuracy of J, E_union and F(E_union, J) per arm; F - J (marginal evidence utility); interaction M3 - M2 - M1 + M0 on F;
checker: separating verdicts, task-weighted excess helpful share over the partition baseline (Qwen vs GLM on the same
probes), share of probes whose accepted set changes; excess utility of single verdicts over partition chance from the
review-only state (as O2/O5 S0) for M0, M1, M2, M3. Incomplete calls (cap or errors) are reported, and their tasks dropped.

## Results (2026-12-01; `results/xmodel.txt`)
Spend: 809,340 prompt + 29,185 completion tokens = $1.26 at the GLM-5.1 price (cap $5 not reached; the per-run
spend files in `xmodel/shadow/*` are priced at the Qwen rate by the scripts and understate this). Complete tasks: Pro 9/10
(one task lacks one GLM review and is dropped), Verified fresh 10/10.
- Checker swap: GLM changes the accepted set on 19/104 (Pro) and 24/97 (Verified fresh) probes, but task-weighted excess
  helpfulness barely moves (GLM - Qwen +2.2 [-2.8, +7.6] and +0.8 [-6.2, +8.5] pp); F changes +1.5 [-1.9, +5.6] and
  -5.0 [-15.0, +0.0] pp.
- Review swap: J +7.1 [-9.5, +23.9] and +5.0 [-10.0, +27.5] pp; F +4.5 [-7.1, +16.2] and +5.0 [+0.0, +15.0] pp.
- Marginal evidence utility F - J: Pro +6.2 (Qwen review) vs +3.7 (GLM review); Verified fresh +7.5 vs +7.5.
- Interaction M3 - M2 - M1 + M0 on F: Pro +0.6 [-1.9, +3.4]; Verified fresh +15.0 [+0.0, +35.1] (10 tasks; fragile).
- Excess utility of single verdicts (review-only state) is unchanged across arms (Pro +4.5 to +7.1, Verified fresh about 0).
Reading (exploratory, 19 tasks): a checker from another family judges differently on about a fifth of probes yet is not
more helpful above chance; a different review moves J more than a different checker moves E; no claim of model
generality. Experimental scope frozen after this run.
