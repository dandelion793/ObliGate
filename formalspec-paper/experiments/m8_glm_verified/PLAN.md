# M8: same strong model on both sides -- GLM-5.1 on the 92 contested Verified tasks (written 2026-11-05, before any output)

**Question.** With Qwen-Plus, our TestGRAD reimplementation reached Pass@1 0.793 on Verified (paper 0.842), and ObliGate
with generated requirements 0.790 (M7). Is the gap to the paper the model? With one of the paper's own models on both
sides, how do TestGRAD (reimplementation) and ObliGate (with generated requirements) compare?

**Model.** GLM-5.1 via DashScope (the paper reports 83.6% Pass@1 with GLM-5.1). DeepSeek-v3.2 is not served on our
DashScope account. Default model settings (thinking on), temperature as in the frozen code. Price used for caps:
$1.40 / $4.40 per million input/output tokens (third-party list; DashScope's official price may differ).

**Budget.** User approved +$40 on 2026-11-05 (total +$70 over the M4 cap). Hard caps: ObliGate chain $16 (requirement generation raised from $4 to $7 two minutes into the run, when it was clearly costing ~$0.07 per task), TestGRAD $34. Together with the ~$10 left of the earlier +$30, the total available is $50.

**Status.** Exploratory; the 92 tasks were already used in M5-M7. Rules fixed now. No code change other than the model
name and price (env `LLM_MODEL`, `LLM_PRICE`, per-process `LLM_CAP_USD`).

## Arms
- **T_glm.** `m4/testgrad_verified.py` unchanged (M6 code, including its debugging fixes); input is the problem
  statement only, as in M6.
- **ObliGate_glm.** Full frozen chain with GLM-5.1: generate requirements (`m4/gen_requirements.py`), context selection
  (`m4/verified_setup.py`, with the generated requirements), probes, checker (`oracle.py --checker-only`), review
  (`llm_judge.py`). Arms J, E, F(E,J). New run directory; M5-M7 files are not modified.
- Order: ObliGate chain first, then TestGRAD (both pull and remove the same images, so they do not run concurrently).

## Metric and rules (contested accuracy and Pass@1 = (343 + sum) / 500; task bootstrap 10,000, seed 0)
1. **Reimplementation fidelity.** T_glm Pass@1 >= 0.820 -> faithful (the Qwen gap was the model); <= 0.800 -> not
   faithful even with the paper's model; between -> partial.
2. **Head-to-head.** F(E,J)_glm - T_glm, paired over tasks: CI lower bound > 0 -> ObliGate better; upper bound < 0 ->
   TestGRAD better; else no detectable difference. Cost per task is reported with it.
3. **Model effect, reported:** each arm GLM vs Qwen (M6, M7), and each arm vs random.

**Smoke-test fixes (before the full run, code only).** (1) GLM-5.1 on DashScope ignores a forced `tool_choice`: when a
submit is forced, only the submit tool is offered (`testgrad.chat`), and read calls emitted anyway get an error reply
(`gen_requirements`). For Qwen-Plus this changes nothing (the forced call was already honored). (2) GLM-5.1 sometimes
sends the requirement list as one bulleted string; it is split into bullets. Smoke outputs: `testgrad_dev/` (1 task,
$0.09, rerun in the full run) and requirement generation on 1 task (about $0.2 in total across attempts).

**Cap change during the run (2026-11-05, no results seen).** Context selection with GLM-5.1 (thinking on) hit its
$0.5 cap after 87/92 tasks; the run was stopped before any probe ran and resumed (finished tasks are skipped).
New per-process caps: context selection +$0.3 (resume), probes $3 per lane, checker $0.5, review $3; TestGRAD lowered to
$30 so that everything stays within $50. Requirement generation finished at $5.92.

**Second stop (2026-11-05, no results seen).** Probe generation with GLM-5.1 exceeded the 120 s request timeout (two
tasks failed after three attempts). Stopped, the timeout made configurable (`LLM_TIMEOUT`, 600 s for M8), the two
failed tasks' error markers removed, and the run resumed (finished work is skipped).

**Third stop (2026-11-06, no results seen).** User approved another +$12 (total available $62). The DashScope account
went into arrears ("Arrearage", HTTP 400) at about 00:32 during probe generation: 53/92 tasks have probes ($8.93 at the
assumed price); the other 39, the checker, the review and every TestGRAD call failed with no output. Failed outputs
moved to `stopped_arrearage/`, error markers removed; the run resumes after the account is topped up (finished work is
skipped). Estimated M8 spend so far: about $15.8 (requirements $5.92, contexts ~$0.6, probes $8.93, smoke ~$0.3).

**Cost comparison added (2026-11-06, user request, before any result).** Reported alongside accuracy, no decision:
tokens per task (input, output; exact from each component's logs), dollars per task at the assumed price, LLM calls,
test executions per task (TestGRAD: steps x 4 candidates; ObliGate: 2 base runs + 4 candidates), and wall-clock time.
TestGRAD now records per-task wall time (`wall_seconds`, from commit b351931, added before its run started). ObliGate's
time is reconstructed from stage logs and file times, so it is approximate (stages ran with different parallelism).

**ObliGate chain incomplete (2026-11-06).** The checker hit its per-process cap ($0.5; overshoot to $1.48 because of
in-flight parallel calls) after 18/198 probes were written, and the review hit its cap ($3; overshoot to $5.97) after
82/368 patches. GLM-5.1's thinking makes each checker/review call cost ~$0.07, about 20x the estimate. The chain then
ran `verified_eval.py` on the partial files; that output is NOT a valid result and is kept only as
`obligate_result_INCOMPLETE.txt` (not interpreted). TestGRAD continues under its $30 cap.
Spend so far (assumed price): requirements 5.92, contexts ~0.6, probes 13.13, checker 1.48, review 5.97,
TestGRAD 5.84 (16 tasks, running), smoke ~0.3: about $33.2 of $62.

**Finishing the ObliGate chain (2026-11-06, user: "run it to the end"; no ObliGate result seen).** The checker and the
review are re-run from scratch with GLM-5.1 **thinking off** (`LLM_THINKING=off`, ~$2 instead of ~$35); requirement
generation, context selection and probe generation keep thinking on, as already run. The partial thinking-on outputs
(18 checker rows, 82 review rows) are set aside in `partial_thinking/` and not used. Caps: checker $1.5, review $2.5.
Disclosed difference from T_glm: TestGRAD's optimizer and checker run with thinking on.

### ObliGate_glm result (2026-11-06; `obligate_result.txt`)
Checker $0.13 and review $0.37 with thinking off; all 198 probes checked, all 368 patches reviewed, no parse failures.
- Contested accuracy: J 0.521, E 0.561, F(E,J) 0.541 (random 0.549). Pass@1 F(E,J) 0.785 (random 0.787).
  F(E,J) - Random -0.008 [-0.090, +0.072]; J - Random -0.028 [-0.101, +0.047].
- Versus Qwen-Plus M7 (same generated-requirements design): F 0.566 -> 0.541, J 0.569 -> 0.521, E 0.572 -> 0.561.
  The stronger model gave more discriminating probes (52 vs 30 tasks with varying outputs) but no accuracy gain.
- Interim, not the pre-registered rule-2 test (TestGRAD has 21/92 tasks): on those 21 tasks, F(E,J)_glm 0.599,
  E 0.623, J 0.583, T_glm 0.813, random 0.607.

**TestGRAD stopped by the user (2026-11-06 evening)** after 23/92 tasks ($7.20). Rules 1-2 cannot be evaluated on 92
tasks; interim numbers (23 tasks, astropy/django only) are descriptive. Images of the two in-flight django tasks
(13344, 13925) may have been pulled by this run; left in place because their origin could not be confirmed.
Spend M8 total: about $35.9 (assumed price).
