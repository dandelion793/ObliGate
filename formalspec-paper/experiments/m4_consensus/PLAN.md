# Consensus among candidates (exploration, 2026-11-03)

**Status.** Exploratory, on dev and on the 80 used test tasks. It changes no frozen result. The novelty check listed consensus as a mandatory baseline, and it was never run.

**Signals, fixed in `m4/consensus_eval.py`, commit 43c078e, before any result.** No LLM, Docker, or labels.
- **Dfull.** Mean Jaccard similarity of a candidate's edited source lines to every other candidate in the task's full pool.
- **Dgroup.** The same, among only the candidates being compared.
- **Cgroup.** Mean share of other compared candidates that gave the same probe output, over differing probes.

Pools are as sampled by the dataset, and their label ratio may not be natural. Selection subsets have one correct and three incorrect candidates, so Dgroup and Cgroup measured there are not helped by label balance.

**Go rule.** Primary signal Dfull, same rule as literal coverage: F(Dfull, J) − J mean at least +0.02 on the 80 tasks and positive on at least 2 of 3 repositories. All signals are reported.

## Result (2026-11-03): NO GO

Full output: `dev_result.txt`, `test_result.txt`. On 80 tasks, F(Dfull, J) 0.615 vs J 0.597, difference +0.018 [-0.024, +0.057], positive on 1 of 3 repositories. Selection 0.358 vs 0.350.

**Artifact warning.** Dgroup has the highest AUC (0.628; F(Dgroup, J) 0.649), but its selection accuracy is 0.245, chance level, and F(Dgroup, J) selects worse than J (0.287 vs 0.350). The AUC comes from label-balanced pools, where correct patches have several correct neighbors. With one correct among three incorrect, the advantage is gone. Do not report Dgroup's AUC as a gain. Cgroup behaves the same way (selection 0.234).

**Data note.** SWEPatchTest has about 500 unused tasks with both labels, including 33 DeepSWE Python and 7 Pro Python tasks, not only the 219 Pro Go/JS/TS tasks. Their task text and images were not checked. No model-of-origin field exists, so a model prior is not possible.
