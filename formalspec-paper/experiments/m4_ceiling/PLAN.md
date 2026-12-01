# Ceiling analysis: can the information to reject a wrong patch be found at all? (2026-11-03)

**Status.** Diagnostic and post hoc, on the 80 used test tasks. Hidden tests and the reference patch are read here only; no selector uses this. It changes no frozen result. Fully automated, no human review.

**Sample.** Per repository, tasks shuffled with a fixed seed, one incorrect balanced-pool candidate per task, until 10 are reproduced (at most 16 tries). Reproduced means that the official run script and parser show an expected test not passing. Others are counted and reported.

**Categories (one per patch).**
- `STATED`: the failure violates something the task text states.
- `INFERABLE`: not stated, but a careful engineer could infer it from the task and ordinary repository conventions.
- `UNDETERMINED`: the task and repository leave several correct options, and the test pins one of them.
- `NOT_PATCH_DEFECT`: the failure comes from the environment or is unrelated to the patch.
- `UNSURE`.

**Classifiers.** `gpt-5.5-2026-04-23` and Qwen-Plus, independently, on the same material: task text, wrong patch, failing tests with output, hidden test diff, reference patch. Seeing the answer causes hindsight bias toward `STATED` and `INFERABLE`, so `UNDETERMINED` is likely underestimated and the ceiling overestimated.

**Reading.** With b the share of `UNDETERMINED` among classified patches, the rough within-task AUC ceiling is 1 − b/2, assuming the rest are perfectly detectable. Report b per model with exact 95% CI, agreement (Cohen's kappa), and per repository counts.

- b at least 0.5 (ceiling at most 0.75): stop adding verifiers and write up the limit.
- Otherwise: `STATED` dominant points to review or model; `INFERABLE` dominant points to repository context.

**Budget.** About $3 at most, with a hard stop.

**Before classification (2026-11-03).** Replay reproduced 10/10 per repository (one ansible task timed out and was skipped). GPT runs at reasoning effort low to fit the budget; Qwen at temperature 0.

## Result (2026-11-03)

Full output: `result.txt`. 30 reproduced patches; cost $1.45 ($1.36 GPT, $0.09 Qwen).

- **UNDETERMINED is rare for both models.** GPT 4/30, b = 0.13 [0.04, 0.31], AUC ceiling about 0.93 [0.85, 0.98]. Qwen 1/30. No patch was UNDETERMINED for both, and 5 were for either.
- **The finer split is unreliable.** GPT: STATED 20, INFERABLE 6. Qwen: STATED 2, INFERABLE 27. Agreement 6/30, kappa −0.04. Only "determined vs not" is usable.
- **Hindsight bias** pushes toward determined, so the ceiling is optimistic. Even halving the determined share would leave it near 0.75–0.8, above our 0.61.
- **The frozen ObliGate misses determined failures.** 17 of the 30 patches were in the balanced pool that ObliGate scored; the other 13 were sampled from beyond it. On those 17, F(E, J) ranked the wrong patch below the task's correct candidates 0.63 of the time (J 0.60, E 0.56). It caught 10 (≥ 0.75) and missed 7 (≤ 0.5). Patches GPT called STATED averaged 0.60.

**Reading.** On this sample, the information to reject most incorrect patches exists in the task or repository, so the limit is the verifier, not the benchmark. The ceiling covers the incorrect side only: false rejections of correct patches are a separate problem. Small sample, model-only classification.
