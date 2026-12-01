# EFCS: Execution-Feedback-Guided Counterexample Search — 20-task pilot, frozen 2026-11-12 before any EFCS output

Development data only (Verified 92 contested, Qwen-Plus probes, M7 ledgers). Exploratory. RELATIONAL is closed.

## Research question
Given a probe that is valid and reaches a changed line of at least one candidate but shows no behavioural difference,
can execution feedback turn it into a discriminating input (raise R_diff|reach), more than spending the same budget on
more S4 probes, and does the new evidence improve patch elimination after the existing checker?

## Selection (label-free, `m4/efcs_select.py`, output `samples/efcs20.json`)
Seed: valid (returned or program exception), reaches >= 1 candidate's changed line (line trace), same output on all 4
candidates. Eligible task: all 4 candidates ran OK in both sets, >= 1 seed, and existing differing probes of both sets
do not split the candidates into 4 classes. 59/92 eligible; first 20 by SHA256("obligate-efcs-20261112|" + task).
<= 3 seeds/task, deduplicated by (per-candidate reached lines, output), ranked by candidates reached then hash. 58 seeds.

## Arms
- B0: frozen E_union (Original + S4 probes, existing verdicts), J = M7 judge, F(E,J).
- B1 (budget control): additional S4 generations (same S4 prompt, temperature 0.2) per task, repeated until the task's
  token use reaches B2's token use on that task (max 4 calls, at least 1).
- B2 (main): per seed, up to 2 rounds. Round input: request text, the 4 candidate diffs (S4 rendering: test files
  removed, shuffled, lettered, cap 6000), the seed probe source, and per-candidate feedback: output and the changed
  lines it reached (file:line, per candidate; "none" if not reached). Output: one self-contained revised probe.
  It is run (traced) on the 4 candidates; if outputs still agree, round 2 gets the new outputs/reach as feedback.
  The model is told never to assume which patch is correct.
- B3 (explicit branch-condition hint): not run in this pilot.
All new probes of an arm are then run untraced on base x2 + 4 candidates (standard harness) and judged by the v2
checker (`verified_main.py oracle --checker-only`), same as existing probes.

## Metrics
Stage 1: mutation validity rate (valid revised probes / attempts); mutation disagreement rate (revised probes with a
stable difference / valid revised probes); task-level gain (tasks gaining >= 1 new valid differing probe), B1 vs B2.
Stage 2: correct-elimination gain = tasks where a new judged verdict rejects >= 1 incorrect and no correct candidate;
false eliminations = new judged verdicts rejecting a correct candidate (count); exploratory accuracy of
F(E_union + E_new, J) per arm vs B0 (20 tasks; no CI-based claim).
## Continue rule (all three, else stop scaling EFCS)
(1) B2 task-level gain > B1 task-level gain; (2) B2 correct-elimination tasks > B1's; (3) B2 false eliminations
< B2 correct-elimination tasks.

## Budget
Estimated ~$0.6 for B2 (<= 116 calls of ~9k prompt tokens), ~$0.6 for matched B1, ~$0.1 checker; hard cap $2.5.

## Amendment 1 (2026-11-13, AFTER the first results; implementation bug, both arms)
The final untraced run concatenated all units of an arm into one module, so one broken unit removed the whole task:
B2 lost all probes on 8/20 tasks (an unterminated ```python fence in one revision -> SyntaxError), B1 lost all probes
on 2/20 tasks (one generation's top-level ImportError). Search-time B2 metrics were unaffected (each revision ran
alone). Fix: every unit (B2: one revision with its seed module's prelude; B1: one generation) is exec'd in isolation;
a unit that fails is skipped. No LLM call is repeated; final runs and the checker are rerun. v0 outputs and summary are
kept in `efcs_v0_assembly_bug/`; both versions are reported. The continue rule is unchanged.
