# Novelty check: requirement-grounded active testing (2026-10-29)

Proposed contributions:
- **C1.** Empirical finding: generated tests lack discrimination on strong-agent patches.
- **C2.** Disagreement-driven tests with an independent, requirement-grounded oracle.
- **C3.** Budgeted active verification.
- **C4.** Fixed-pool, fixed-cost evaluation.

## Closest work

| Work | Setting | Discriminating inputs/tests | Oracle that decides which behaviour is right | Budget |
|---|---|---|---|---|
| **TestGRAD** (arXiv 2610.10242, Oct 2026) | SWE-bench Verified, ensembles of 6 leaderboard agents | Iteratively evolves the repo suite until some test passes on some candidates and fails on others; failure-pattern memory | A **checker agent** picks after the differential test is found. No requirement/spec grounding, no abstention | Fixed T=8 steps; 0.7–1.7M tokens per instance; adaptive budget is explicitly left to future work |
| **S\*** (arXiv 2502.14382, EMNLP-F 2025) | Competitive programming (LiveCodeBench), standalone functions | Clusters samples by outputs on generated inputs, then synthesises distinguishing inputs per cluster pair | LLM picks the "superior" sample from the execution results; no requirement anchor | Pairwise tournament |
| **CodeT** (ICLR 2023) | Function-level code generation | Generated tests | **Consensus**: dual execution agreement, i.e. majority | None |
| **PATCH-SIM / TEST-SIM** (ICSE 2018) | APR (Defects4J) | Generated inputs; execution-trace similarity | Heuristic: behave like the original program on passing tests, differently on failing ones | None |
| **PatchDiff** (ICSE 2026) | SWE-bench evaluation | Differential tests between a plausible patch and the gold patch | The gold patch (evaluation, not selection) | — |
| **SWEPatchTest** (arXiv 2610.18004) | The benchmark we use | Agents write validation tests | Harness labels | — |
| **R2E-Gym, SWE-RM** | SWE-bench Verified | Testing agent plus an execution-free verifier | Trained verifier / hybrid fusion | — |

## Consequences for our claims

- **C1 overlaps SWEPatchTest.** That paper already reports that discrimination is "far from solved": high reference recognition comes with low joint validation, and correct patches are often rejected. Our C1 must be the *verifier-side diagnosis*:
  - share of tests that are over-strict, weak, or discriminative;
  - filtering and adjudication cannot create discrimination (two dev nulls);
  - the result holds for both Agentless-style tests and requirement tests.
- **"Disagreement-driven tests" alone is not novel.** TestGRAD and S\* both do it.
- **What remains open:**
  - **C2′.** The oracle comes from the *requirement ledger*: expected behaviour is derived before seeing candidate outputs, with explicit abstention when the requirement does not determine it, plus base-commit behaviour for unchanged-behaviour obligations. TestGRAD, S\*, and CodeT decide with a checker LLM, an LLM preference, or consensus.
  - **C3.** Value-of-information budget allocation, i.e. verify disagreements that can change the top-ranked patch. TestGRAD lists adaptive budgeting as future work.
  - **C4.** Cost-matched comparison. TestGRAD spends 0.7–1.7M tokens per instance; we report quality against tokens. We also use leak-free SWE-bench Pro and multi-family SWEPatchTest pools.
- **Mandatory baselines for the prototype:**
  - **B-diff-checker** (TestGRAD/S\*-style): same disagreement inputs, but an LLM picks the candidate from the observed outputs without a requirement-derived expectation. This is the key ablation for C2′.
  - **B-consensus** (CodeT-style): majority behaviour cluster wins.
  - **F(A4, J):** the current best, R2E-Gym-style fusion.
  - Agentless n40.
  - Token-matched judge consensus.

## Update 2026-11-06: four more selectors, read in full text (arXiv HTML)

| Work | Setting and pool | Selection signal | Execution / LLM at selection | Headline numbers (as reported) | Cost |
|---|---|---|---|---|---|
| **PatchFusion** (arXiv 2607.01597, Jul 2026, preprint) | Verified; 6 leaderboard submissions per bug (Live-SWE-agent Opus 4.5 and Gemini 3 Pro, TRAE Doubao, Rovo Dev, EPAM, ACoder); also Multilingual, Defects4J | Cross-candidate agreement: duplicate support, neighbourhoods by file/identifier overlap, Copeland vote over 4 static signals, representative by token centrality, then fuse edit atoms supported by >= 2 candidates (may build a new patch) | No tests, no LLM | Verified 426/500 vs random 388.0, best single source 396, ceiling 443 (96.2% of ceiling). Static baselines: token medoid 403, Patch Borda 403, Copeland 403, hunk consensus 397; DeepSeek-V4-Pro listwise LLM selector 396; Agentless (tests) 392 | 3.3 ms/bug; LLM selector 1.26 s, Agentless 386 s |
| **Agentic Rubrics** (arXiv 2601.04171, Jan 2026, preprint) | Verified 500; 16 rollouts of Qwen3-32B / Qwen3-Coder-30B-A3B | A rubric agent (Claude Sonnet-4.5, SWE-Agent tools, 30 turns, issue + repo) writes weighted criteria on 4 axes (file change, spec alignment, integrity, runtime); GPT-5 judges the patch per item; weighted score | No execution; LLM judge sees issue, rubric, final patch | Best@16: 40.6 / 54.2 vs random 22.6 / 39.6, oracle 51.4 / 65.6, self-consistency 33.2 / 47.6, patch classifier 37.1 / 50.2, agentic tests 33.6 / 49.0. No repo access: -4.0 / -1.4 points. Weak rubric models (~43-45) vs frontier (~54) | $0.29 per instance for Best@16 (rubrics), vs $0.52 tests |
| **R4P** (arXiv 2510.22775, EMNLP'26 Findings) | Verified; Mini-SE policy, 16 patches | Trained group-wise verifier (Qwen2.5-Coder-32B, GRPO on 7.6k groups from SWE-Gym), judges 4 patches against each other; filter then pick | No execution; trained model | Verifier accuracy 72.2% (GPT-5 76.2, Gemini-3.1-pro 73.8). Mini-SE Pass@1 26.2% -> 32.8% with R4P selection at 16 | < 1 s per instance vs 50 s golden tests; 32 H20 GPUs, ~7 days training |
| **TestPrune** (arXiv 2510.18270, FSE 2026) | Lite and Verified; Agentless (40 candidates), SWE-agent, Trae (single patch) | LLM localizes suspicious functions, picks 10 test files, coverage-greedy minimization to ~9-11 regression tests; Agentless keeps patches with fewest regression failures, then reproduction tests, then majority vote | Executes regression tests; LLM only to choose tests | Verified Agentless/Claude-3.7: 254 -> 260 (regression only), 278 with Otter repro tests (+9.4% rel.); Trae/Claude-3.7: 325 -> 351 | $0.02-0.05 per instance; suite 23m49s -> 52 s |

### What changes for our claims
- **Consensus is a strong, free baseline on strong-agent pools.** PatchFusion's static agreement selectors beat
  both an LLM selector and test-based Agentless on Verified. Our M5/M8 Verified pool (4 strong agents) is the same
  regime. We have not run any consensus baseline there. **Mandatory:** token medoid / Borda-style agreement on the
  same 92 contested tasks (no API cost), and on the Pro pools.
- **Pool complementarity decides the ceiling of selection.** PatchFusion stresses that gains track complementarity,
  matching our Verified ceiling analysis (random 0.787, oracle 0.870 in TestGRAD's N=4).
- **Agentic Rubrics is the closest work to requirement-grounded review J (and M7).** It already shows that an
  agent-written, repo-grounded checklist plus an LLM judge beats a patch classifier and agentic tests, and that repo
  grounding matters. Our C2' must be stated as: the requirement ledger is used as the oracle for *executed probe
  outcomes* (with abstention and base-commit preservation), not only as a judge rubric. Their review-only J analogue
  is exactly our J arm; F(E,J) over J is our differentiator.
- **TestPrune and R4P** are complementary rather than competing: TestPrune is regression-test pruning for validation;
  R4P is a trained execution-free verifier. Both should be cited; R4P's group-wise judging is close to our group
  review experiments.
- **Not directly comparable numbers.** PatchFusion (6 sources, 426/500, may synthesize a new patch), TestGRAD (N=4
  of a different 6-agent set, 84.2%), Agentic Rubrics (16 rollouts of weak policies) use different pools.
- Caveats: read from arXiv HTML via a summarizer; the last 4-40k characters of each page were not read. PatchFusion
  and Agentic Rubrics are preprints.
