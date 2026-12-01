# M6: TestGRAD reimplemented on our SWE-bench Pro setting (written 2026-11-04, before any result)

**Question.** TestGRAD (arXiv 2610.10242) reaches 84.2% Pass@1 on SWE-bench Verified (N=4), where our method is at or below
random (experiments/m5_verified). Verified leaves only 8 points between random and oracle. On our Pro setting (1 correct +
3 incorrect, base 0.25, ceiling 1.0) does TestGRAD still beat ObliGate, and does fusing the two beat TestGRAD alone?

**Status.** Exploratory. The 80 test tasks were already used by the pre-registered M4 test; these rules are fixed before
any TestGRAD output exists. No public TestGRAD code exists, so this is our reimplementation from the paper.

**Budget.** The user approved an extra $30 on 2026-11-04 (M4 cap was $35; $32.3 spent). This experiment stops itself
at $28 of Qwen-Plus spend, dev debugging included. All LLM calls use Qwen-Plus (the same model as ObliGate).

## Data (unchanged from M4)
- Tasks: the 80 test tasks in `experiments/m4_decisive/test_done.json` (ansible 14, openlibrary 32, qutebrowser 34).
- Candidates: the same 16 per task (c0..c7 correct, w0..w7 incorrect) from `experiments/m4_decisive/run`.
- Debugging only: up to 3 dev tasks (`m4_decisive/dev_tasks.json`). Dev runs only fix crashes and prompt-format bugs; no
  threshold or prompt choice is made from dev scores.

## Reimplementation (from the paper's method section)
- **Optimizer input.** The task text every generator in M4 receives (`v1_task.instruction_text`: issue, requirements,
  interface). The optimizer never sees candidate patches, hidden tests, or labels: Optimizer(L, y_t, m_t).
- **Read.** Tools over a clone of the base commit with `.git` removed (no history, so no future fix is visible):
  `list_dir`, `read_file`, `grep`. The system prompt asks for the paper's six-aspect checklist (project imports, assertion
  utilities, setUp/fixtures, test base classes, expected values from similar tests, helper functions). Step 1 allows 12 tool
  calls; the optimizer ends step 1 with the checklist, which later steps receive instead of the raw reads (they may make up
  to 4 more calls). Tool output is cut at 4,000 characters.
- **CRUD update.** One `submit_update` per step: `write` (full content of a new test file), `edit` (exact old/new string
  replacement in an existing or already-written test file: Update), `delete` (pytest node ids to deselect: Delete). Only
  files named `test_*.py` under a `test`/`tests` directory may be touched. The suite y_t is the base repository plus all
  edits so far; the files run are the ones touched.
- **Forward pass.** Each of the 16 candidates is applied on the base commit, the touched files are overwritten with their
  y_t contents, and pytest runs those files (deselecting deleted nodes) in the official Pro image without network.
  Per-node status comes from the JUnit report.
- **Differential loss.** L(y_t) = 0 if some node passes on at least one candidate and does not pass on at least one other
  (candidates whose run timed out or whose patch failed to apply are left out); otherwise 1.
- **Feedback on L = 1.** Per node: all-pass or all-fail, plus one failure message (1,500 characters).
- **Failure Pattern Momentum.** Each failed update is stored as its normalized added lines (whitespace collapsed, blank and
  comment lines dropped). Momentum = maximal contiguous line sequences (length >= 2) present in at least beta = 2 failed
  updates; the 5 longest are given to the optimizer as directions that already failed.
- **T_max = 8** steps.
- **Checker.** Called once, in a separate context, only when L = 0. It sees the task text and, for up to 15 differential
  nodes (most balanced split first), the test source, how many candidates pass and fail, and one failure message. For each
  node it answers PASS (passing is the correct behavior), FAIL, or UNSURE. It does not see candidate diffs.
- **Score.** T(c) = number of decided differential nodes where c's outcome matches the checker's verdict. A candidate that
  timed out or failed to apply gets no score (ranks last). If L never reaches 0, all candidates tie (TestGRAD abstains).

**Adaptation (disclose).** TestGRAD selects one patch per run of N candidates. Running it once per 4-candidate subset
(120 per task) is unaffordable, so it runs once on the 16-candidate pool and the per-candidate score T is evaluated on the
same 120 subsets as every M4 arm. The loss is computed on the pool, so it can reach 0 because of a candidate outside a
given subset; such a subset then ties.

## Metrics (same code path as `m4/v2_eval.py`)
Within-task AUC on the 16-candidate pool; selection accuracy over the 120 subsets per task (seed `"{task}-v2"`, 1 correct +
3 incorrect, ties count fractionally); 95% task-level bootstrap (10,000 resamples, seed 0).

Arms: T; J; F(E,J) (ObliGate); F(A4,J); fusions F(T,J) and F(T,F(E,J)) by the same rank averaging.

## Decision rules (selection accuracy, paired over the 80 tasks)
1. **TestGRAD vs ObliGate:** report T - F(E,J) with CI.
2. **Fusion beats TestGRAD** if F(T,F(E,J)) - T or F(T,J) - T has CI lower bound > 0. Two comparisons, so either one
   passing is reported with that caveat. If neither passes: our components do not add to TestGRAD on Pro.
3. **Reading.** If T - F(E,J) has CI lower bound > 0 and rule 2 fails, ObliGate is dominated on Pro too, and we recommend
   the empirical-study framing. If T - F(E,J) has CI upper bound < 0.05 (TestGRAD no better on Pro), the paper can claim
   TestGRAD's advantage does not carry to the harder setting, and fusion is the method direction.

Also reported: tasks reaching L = 0 and at which step; share of subsets with a differential node; mean tokens and dollars
per task; per-repository rows.

## Result (2026-11-05; `result.txt`, run log `test.log`)
All 80 tasks ran, no errors; Qwen-Plus spend $8.32 (test) + $0.29 (dev debugging). Dev fixes before the test run were
code-only: force `submit_update` when tool calls run out, sanitize invalid tool-call JSON in the echoed history, raise
the output limit to 12,000 tokens, ask for test files under 200 lines.

- Loss reached 0 on 42/80 tasks; 42% of subsets contain a separating checked node; 200k optimizer tokens per task.
- Selection: T 0.268 [0.228, 0.312] (base 0.25); J 0.350; F(E,J) 0.376; F(T,J) 0.336; F(T,F(E,J)) 0.351.
- T - F(E,J) -0.109 [-0.180, -0.040]. Rule 2 passes formally (F(T,F(E,J)) - T +0.083 [+0.032, +0.137]) only because T
  is near chance; both fusions are below F(E,J) alone, so adding T does not help ObliGate. Rule 3 reading: "TestGRAD no
  better on Pro" -- for OUR reimplementation, which is not validated against the paper's 84.2% on Verified.
- Post-hoc diagnosis (not pre-registered): of 225 checked differential nodes, passing favored correct candidates on 144
  and incorrect ones on 75, but checker verdicts were right on 106 and wrong on 106 (chance). Pass-count on differential
  nodes without the checker: 0.291 [0.249, 0.337].

## Addendum: validating the reimplementation on Verified (written 2026-11-05, before any Verified TestGRAD output)
User request: run the reimplementation unchanged on the 92 contested Verified tasks of experiments/m5_verified, to see
whether it reproduces the paper's 84.2%. This is TestGRAD's own N=4 setting: one run per task on its 4 candidates, no
subset adaptation.
- Code: `m4/testgrad_verified.py` wraps `m4/testgrad.py` unchanged except test execution: the official SWE-bench test
  command per repository/version runs the touched test files (directives from the harness's `get_test_directives`), and
  the official log parser gives per-test status. Django `tests.py` files may be edited. Delete (deselect) works only on
  pytest repositories. The harness's reinstall step is skipped (no network); this only matters for compiled code.
  psf/requests gets PYTHONPATH=/testbed because its image installs it non-editable.
- Debugging: up to 3 contested tasks (one django, one sympy, one sphinx), code fixes only; their outputs are deleted
  and they are rerun in the full run.
- Metric: Pass@1 = (343 + sum over contested tasks of the selected candidate's correctness, ties fractional) / 500.
- Reading, fixed now: Pass@1 >= 0.820 -> the reimplementation is close to the paper (within ~2 points), and the Pro
  result counts as evidence about TestGRAD. Pass@1 <= 0.800 -> the reimplementation is not faithful enough; the Pro
  comparison is reported only as "our reimplementation". In between -> partial; reported with both numbers.
- Spend cap for this addendum: $13 (remaining from the +$30: about $21.4).
- Amendment (2026-11-05, debugging on the 3 tasks, before the full run; code fixes only):
  1. `m4/testgrad.py`: tolerant parsing of tool arguments (raw control characters, invalid backslash escapes, one
     missing closing bracket). Without it, 122 of 448 optimizer steps in the Pro run ended with no update, so the Pro
     result above under-states our reimplementation; Pro is rerun with the fixed code if budget allows.
  2. `timeout 900 env <test_cmd>` (SymPy's command starts with an environment assignment).
  3. PYTHONPATH=/testbed for every repository: old Django images install Django as an egg, so without it candidate
     patches never reached the tests.
  4. The optimizer is told Django's runner collects only unittest TestCase classes, and on an empty collection it sees
     the start and end of the log.
  Debug spend: $1.06. Debug outputs are kept in verified_dev*/ and the 3 tasks are rerun in the full run.

### Verified result (2026-11-05; `verified_result.txt`, run log `verified.log`)
All 92 contested tasks ran; Qwen-Plus spend $8.38 (plus $1.06 debugging).
- Pass@1 **0.793** (random 0.787, ObliGate 0.778, paper 0.842). Contested accuracy T 0.581 vs random 0.549,
  T - Random +0.032 [-0.011, +0.072]. Pre-registered reading: **not faithful enough**. The Pro comparison is reported
  only as "our reimplementation of TestGRAD", not as evidence about TestGRAD itself.
- Loss reached 0 on 26/92 tasks (django 15/41, sympy 5/16, sphinx 0/11, astropy 0/7, requests 0/5).
- Post-hoc (not pre-registered): on the 26 converged tasks T selects correctly 0.737 vs random 0.625; on the 66
  non-converged tasks T abstains (0.519 = random). The gap to the paper is mainly convergence (the optimizer rarely finds
  a separating test with Qwen-Plus in 8 steps), not the checker. 70 of 601 steps still had invalid tool arguments.
- Spend from the +$30 so far: about $18.1 (Pro $8.61, Verified $9.44).
