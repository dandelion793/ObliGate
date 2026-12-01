# Group review with probe evidence (exploration, 2026-11-02)

**Status.** Exploratory, dev tasks only. The frozen study is unchanged. Test tasks are not used. Dev is 32/34 ansible, so passing here selects a design and proves nothing.

**Question.** Does the review improve if the model compares candidates and sees their real behavior, instead of a separate probe score being fused in afterwards?

**Model.** `gpt-5.5-2026-04-23`, reasoning effort medium, chosen by the user. Prices assumed: $5 / $30 per million input / output tokens, from public aggregators; to be checked against the OpenAI invoice.

**Arms.** All arms use the task text, requirement list, and source diffs truncated as in the frozen review.
- **J55.** The frozen single-patch review prompt, on the new model.
- **G0.** Group review: up to 4 candidates in one call under shuffled letters, with a probability per patch.
- **G1.** G0 plus raw probe outputs: for each probe on which the group differs, its source, base output, and each patch's output. No checker verdicts.

**Grouping.** Each task's balanced pool is split at random into groups of up to 4, twice (seed = task + round). A candidate's score is the mean of its two probabilities. Candidate IDs never reach the model.

**Baseline.** F(E, J) with the frozen Qwen review and checker: dev AUC 0.713.

**Gate G (dev, within-task AUC, paired by task).**
- G-a. G1 − F(E, J): mean above 0, 95% CI lower bound above −0.02.
- G-b. G1 − G0: mean above 0.

Passing both justifies step 2 (evidence-seeking checker) on dev. It justifies no claim.

**Reported without a gate.** J55, G0, F(E, J55), F(E, G1), selection accuracy, per-repository means, tokens, cost.

**Budget.** A hard stop in the script at the amount set for the run. Remaining M4 budget before this run is about $16.9 of $35, not counting the gpt-6-astra annotation.

## Run log

**Pilot, 2026-11-02.** Two dev tasks were started, 43 calls of 53 before the cap, cost about $3.69 at the assumed prices. The $3.00 cap overshot by $0.69, because calls already in flight finish after the cap is reached. Measured cost per call: J55 $0.057, G0 $0.141, G1 $0.107. All replies parsed, and all were served by `gpt-5.5-2026-04-23`. No AUC or label was computed from the pilot.

**Stopped.** The full design needs 938 calls, about $90 at these rates, against about $13 left of the $35 cap. Waiting for a user decision.

**Amendment, 2026-11-02, before any result (user chose option A).** Arms G0 and G1 run on Qwen-Plus, the model of the frozen baseline, at temperature 0 with 1500 maximum output tokens, in `qwen/`. J55 is dropped, and J is the frozen Qwen review. Gate G is unchanged. So this run tests grouping and raw probe outputs, not a stronger model. The gpt-5.5 pilot rows stay unevaluated. Run cap: $4.

## Result, Qwen arms (2026-11-02): Gate G failed

Full output: `qwen/dev_result.txt`. 488 calls, none unparsed, no candidate missing. Cost of this run $1.92.

- G-a failed: G1 0.692 vs F(E, J) 0.713, difference -0.021 [-0.070, +0.026].
- G-b passed: G1 - G0 +0.096 [+0.034, +0.162].
- Grouping alone did not help: G0 0.596 vs J 0.622, difference -0.026 [-0.097, +0.040].
- Selection: G1 0.456, F(E, J) 0.494, G0 0.339, J 0.383.

**Reading.** Showing raw probe outputs to the review helps on dev, and comparing patches does not. G1 reaches about what F(E, J) reaches without checker calls, but it does not beat it, and no stronger model was tested. The probe signal looked strong on dev before and then did not transfer, so G-b says nothing about unseen repositories. By rule, step 2 is not justified. The gpt-5.5 arms were not run.
