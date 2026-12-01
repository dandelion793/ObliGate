# Experiment B: RELATIONAL (metamorphic relations) 20-task pilot — frozen 2026-11-12 before any MR output

Protocol v1.0 (user), with the deviations listed at the end. Exploratory; development tasks only.

## Sample
SHA256("obligate-relational-20261112|" + task_id) ascending, first 10 of Verified 92 contested and first 10 of Pro
test 80 (`samples/relational20.json`). Tasks without a relation are kept; no resampling.

## Generation (Qwen-Plus, one call per task, temperature 0.2)
Input: the request text only (Verified: problem statement; Pro: problem statement + official requirements +
interface), symbol locations and up to 4 base-commit source files (the probes' context). No candidate patch, no
candidate output, no hidden test, no label, no generated ledger. Output: at most 3 MRs, each with type, verbatim
quote, quote location, support (explicit | inferred), precondition, source input, follow-up input, assertion, and an
executable function `probe_mr<k>_<name>()` returning {"applicable": bool, "holds": [bool, ...]} over at most 2
input pairs. No relation stated -> empty.

## Validation layers (per MR)
1 Exact quote: verbatim after whitespace/case normalisation, >= 15 characters, in the request text (checker_v3.quote_ok).
2 Explicit support: two automated, independent judges (Qwen-Plus and GLM-5.1, thinking off) see only the request text,
  the quote and the relation statement (no code, no outputs); explicit only if both say yes; disagreement -> unknown.
3 Executable: returns (no environment/construction error) on at least one candidate.
4 Applicable: "applicable": true on that run.
5 Discriminating: holds/violated differs among candidates.
6 Safe elimination (labels, evaluation only): every violating candidate is incorrect.
Trusted MR (C1) = layers 1-4. Inferred MR (C2) = layers 3-4 only.
Execution: base + all candidates (Verified 4; Pro balanced 16), same harness as probes.

## Arms (accuracy exploratory only on 20 tasks)
C0 F(E_union,J) (union probes, existing checker verdicts, existing J); C1 = C0 with trusted-MR violations added to E;
C2 = C0 with all executable+applicable MR violations added. C3 (same-budget ordinary probes) not run in this pilot.

## Metrics
Task-level yields Y_explicit, Y_executable, Y_useful (= trusted and discriminating and safe), with numerators,
denominators and Wilson 95% intervals, Verified and Pro separately; count of correct candidates wrongly rejected.

## Gate for scaling up (all three)
G1 >= 5/20 tasks with a trusted executable MR; G2 >= 3/20 tasks with a useful MR; G3 no trusted MR rejects a
correct candidate. Otherwise stop RELATIONAL and analyse why yield is low.

## Budget
~ $0.5 (20 generation calls + ~2x60 judge calls); Docker only for execution.

## Deviations from protocol v1.0
- "Two human reviewers" replaced by two automated judges from different model families (project rule: fully
  automated, no human review). Judges never see candidate code or results.
- The protocol's JSON schemas were not available locally; records follow its field list.

## Amendment 1 (2026-11-12, after generation only; no execution, judge, label or accuracy seen)
Run v0 produced format-inconsistent replies: the module-level RELATIONS dict was written empty before the functions
while relation functions followed (e.g. 3 relation functions for astropy-8707, RELATIONS = {}), so every task parsed
to 0 relations. This measures the format, not the yield. v0 outputs are kept in `proposals/relational_v0_format_failure/`
and logs `logs/relational_v0_*.log`. Fix: the reply is a ```json list of relation objects (with "function") followed by
a ```python block with those functions. Nothing else changes (rules, inputs, model, layers, gate). Both runs reported.
