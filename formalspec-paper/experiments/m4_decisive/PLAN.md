# M4: Decisive experiment for Route B (pre-registered 2026-10-28, before any M4 result)

**Question.** On unseen tasks and identical candidate patches, do requirement-derived obligation tests (ObliGate) rank patches better than Agentless-style reproduction tests? The answer decides whether test generation is a contribution of the Route-B paper ("requirement-guided adaptive verification") or only the adaptive controller is.

## Data (frozen)
- **Tasks:** all SWE-bench Pro Python tasks in SWEPatchTest (`anonymous-swepatchtest/SWEPatchTest`, file `data/swepatchtest_v2.jsonl`, 5,051,421,080 bytes), minus the 7 that overlap our m3 pilot (development contamination). That leaves 116 tasks: ansible 46, openlibrary 34, qutebrowser 36. The list is `tasks.json`, written from `datasets/swepatchtest/heldout_python_mixed.json`, and its SHA-256 is `daba0b499a576db382512b12bf97bb8ec66e4398690dfe6b0da36ab3fdb6be58`.
- **Benchmark version:** V1 throughout. SWEPatchTest's labels come from the V1 official evaluation, so we use V1 instructions (`problem_statement` + `requirements` + `interface` from HF `ScaleAI/SWE-bench_Pro`, config `v1`) and V1 images (`jefzda/sweap-images`). V1 requirements are less explicit than V2's. Caveat: V1 images keep the fixing commit in git history. Repair-time code reads only the base commit, and this is disclosed.
- **Candidates per task (seed 0):** 16 drawn from SWEPatchTest's labeled pools.
  - *Balanced pool*: 8 correct + 8 incorrect. Used for ranking metrics.
  - *Hard pool*: 2 correct + 14 incorrect, i.e. 12.5% correct. Used for Best-of-4, approximating a weak generator.
  - Candidates come from 7 model families, which addresses the "one agent, one model" criticism.

## Arms (all scored on identical candidates and identical execution)
| ID | Selector |
|---|---|
| A0 | Random (expected value) |
| A1 | Regression only: our filtered regression set, Agentless rule "fewest failures" |
| A2 | **Agentless-style, faithful**: 40 sampled reproduction tests (Agentless prompt, commit 5ce5888), keep tests printing "Issue reproduced" on base, majority-vote to one test. Patch rule: fewest regression failures → reproduction test passes ("Issue resolved") → plurality over normalized patches |
| A3 | Agentless-style, **token-matched** to A4: 8 samples, same rules |
| A4 | **ObliGate** (`o + 0.5 r`), collection handling fixed (leakfree_v2 ≥ 0a48d5c) |
| A5 | ObliGate-D portfolio. Included only if its m3 pilot check is no worse than A4, and only after "patch-caused collection / apply failure = reject" is fixed |
| A6a–c | A4 ablations: no symbol grounding / no failure-reason filter / no pinning filter |

Model for all test generation: qwen-plus (DashScope), temperature as in each original. Same structured runner (`analysis/structured_runner.py`) for all arms. Outcomes are PASS / ASSERTION_FAIL / TEST_ERROR / COLLECTION_ERROR / SKIP / TIMEOUT / APPLY_FAIL.
- A **patch-caused** COLLECTION_ERROR or APPLY_FAIL counts as a **rejection** of the candidate.
- A test that is broken on base (validated at generation) causes abstention.

## Metrics
- **Primary:**
  - **within-task AUC** (correct vs incorrect pairs inside each task), averaged over tasks, on the balanced pool;
  - **Best-of-4** on the hard pool (expected over all 4-subsets, i.e. exact combinatorics).
- **Secondary:**
  - MRR;
  - abstention rate (tasks without a usable suite);
  - all-pass acceptance precision and recall;
  - suite generation success rate;
  - LLM tokens per task; container seconds per candidate.
- **Uncertainty:** task-level bootstrap (10,000 resamples) 95% CIs; paired difference A4 − A2 per task. Report per repository.
- **Stability (subset):** 30 tasks (10 per repo, seed 1), regenerate A4 and A2 tests 3× and report AUC variance.

## Decision rules (fixed now)
- **GO-method:** mean within-task AUC(A4) − AUC(A2) ≥ 0.05, with its 95% CI excluding 0, **and** Best-of-4(A4) ≥ Best-of-4(A2). → Test generation is a contribution; proceed to the full Route-B paper.
- **PIVOT-controller:** the CI of A4 − A2 includes 0. → The paper's contribution is the adaptive controller. Use the better of A2/A4 as its signal and do not claim the test generator as novel.
- **STOP-workshop:** A4 significantly worse than A2 (CI entirely below 0), **or** A4 abstains on > 30% of tasks. → Submit the current draft as a workshop paper.
- Ablations (A6) and A5 are reported regardless and do not change the decision.

## Stage 2 (offline, same data, no extra cost)
Adaptive controller simulation on the hard pool: sample candidates sequentially; stop when the requirement-level signal reaches a threshold (thresholds fixed in advance: all obligation tests pass; ≥ 50%). Report expected resolved tasks against expected candidates consumed, compared with fixed k ∈ {1, 2, 4, 8}.

## Budget (approval required)
| Item | Tokens (estimate) | Cost at $0.40 in / $1.20 out per M |
|---|---|---|
| A4 generation, 116 tasks × ~13k | 1.5M | ~$1 |
| A2 faithful, 116 × 40 samples × ~2.6k | 12M | ~$7 |
| A3 token-matched, 116 × 8 × ~2.6k | 2.4M | ~$1.5 |
| A6 ablations, 3 × 1.5M | 4.5M | ~$3 |
| Stability, 30 tasks × 3 × (13k + 104k) | 10.5M | ~$6 |
| **Total** | **~31M** | **~$19 (upper bound $35)** |

- **Docker:** about 116 × 16 candidates × (A4 + A2 + A3 + A6) executions. At about 1 minute per candidate run with 6 in parallel, this is about 20–25 h wall-clock. No API cost.
- **Disk:** 64 V1 images still need pulling (~1 GB each), but the root disk has 55 GB free. Images are pulled and processed in batches of 15 and removed after their batch; work stops if free space falls below 30 GB.
- **Known risk:** qutebrowser needs Xvfb. If more than 20% of its runs time out, the repo is reported separately and excluded from the primary metric (decided now).

## Approval
- 2026-10-28: user approved the M4 LLM budget (cap $35). Spent so far: $0.

## Clarifications (fixed 2026-10-28, before any M4 result; smoke-test tasks are used only to find bugs)
- **Outcome mapping, all arms.** Every scored node was valid on base, so under a candidate ASSERTION_FAIL, TEST_ERROR, and COLLECTION_ERROR count as **patch-caused failures**. TIMEOUT, SKIP, and RUNNER_ERROR make that node abstain. A candidate whose patch does not apply is rejected (fails everything). A candidate whose container times out abstains and ranks last.
- **No usable signal.** ObliGate falls back to regression-only, as Agentless does when it has no verified reproduction test. If regression is also empty, the arm is random on that task (within-task AUC 0.5, selection at the random expectation). No task is dropped from any arm.
- **Agentless ranking** = lexicographic (fewest regression failures, then reproduction test "Issue resolved"). Ties are broken uniformly at random, standing in for Agentless's plurality vote, because SWEPatchTest candidates are near-unique.
- **A3 (token-matched)** reuses the first 8 of A2's 40 samples, so it has no separate generation.
- **Ablations.** Only "no grounding" (A6a) needs a new generation. "No failure-reason filter" (A6b) also keeps the tests the filter discarded, from the same A4 generation. "No pinning filter" (A6c) uses A4's pre-filter regression set.
- **Best-of-4** is exact over all C(16,4) = 1820 subsets of the hard pool.

## Run
- 2026-10-28: full run launched with code at leakfree_v2 714a358, 3 shards, output in `run/`.
