# M7: LLM-generated requirements for ObliGate on Verified (written 2026-11-05, before any output)

**Question.** In M5 (experiments/m5_verified) the review J was below random on the 92 contested Verified tasks, while on
SWE-bench Pro, where each task ships requirements and interface text, J was the strongest single signal. Hypothesis: J
needs a requirement ledger. If an LLM writes that ledger from the issue and the base-commit code (no tests, no patches,
no history), does J, and ObliGate F(E,J), beat random on Verified?

**Status.** Exploratory; the 92 tasks were already used in M5 and M6. Rules below are fixed before any output.
Note: SWE-bench Pro's requirement texts were written by annotators who knew the reference fix; generated ledgers here
see only what a deployed tool would see.

## Method
- Generator (`m4/gen_requirements.py`, Qwen-Plus): sees the problem statement and read-only tools (`list_dir`,
  `read_file`, `grep`, the same as M6) over a clone of the base commit with `.git` removed, up to 10 tool calls, then
  submits (a) requirement bullets in SWE-bench Pro style (observable behavior, naming the affected functions/files the
  issue implies, including behavior that must be preserved) and (b) new public interfaces, if any. It is told not to
  propose an implementation and not to invent behavior the issue does not imply. One generation per task, temperature
  0.2. No candidate patch, test, or label is visible.
- The generated text fills `requirements` and `interface` in `verified_task.load_task` (selected by an environment
  variable; default behavior unchanged).
- Re-run with frozen ObliGate code: the probe checker (`oracle.py --checker-only`, on the M5 probe outputs, which stay
  as they are: probe generation is not re-run) and the review (`llm_judge.py`). Outputs go to this directory; a new run
  directory links to M5's candidates and probes, so M5 files are not modified.
- Arms: J', E' (checker with the ledger), F(E',J'); M5's J, E, F(E,J) for comparison.

## Metric and rules
Contested accuracy and Pass@1 = (343 + sum) / 500, as `m4/verified_eval.py`; task bootstrap 10,000, seed 0.
1. **Primary.** F(E',J') - Random, contested accuracy: CI lower bound > 0 -> "generated requirements rescue ObliGate on
   Verified". Upper bound < 0 -> "still harmful". Otherwise inconclusive.
2. **Mechanism.** J' - J paired over the 92 tasks: CI lower bound > 0 -> the ledger helps the review.
3. Reported, no decision: Pass@1 of each arm, per-k breakdown, E' - E.

**Budget.** Estimated $1-2 of Qwen-Plus; hard stop $3. From the remaining +$30 approval (about $11.9 left).

## Result (2026-11-05; `compare.txt`, `result.txt`)
All 92 tasks got a ledger (6-8 bullets typical); spend $1.85 (generation $1.47, checker $0.05, review $0.33).
- Contested accuracy, M5 -> M7: J 0.480 -> 0.569, E 0.579 -> 0.572, F(E,J) 0.499 -> 0.566 (random 0.549).
  Pass@1 F(E,J) 0.778 -> 0.790 (random 0.787, TestGRAD reported 0.842).
- Rule 1: F(E',J') - Random +0.017 [-0.078, +0.111] -> **inconclusive** (no longer below random, not shown above it).
- Rule 2: J' - J +0.089 [+0.000, +0.178] -> passes, but the lower bound is at zero (borderline).
  Review direction flips: mean p_correct(correct) - p_correct(incorrect) -3.2 -> +3.0 points.
- By k (post hoc): with 1 of 4 correct, F 0.317 -> 0.478 (random 0.250); with 2 of 4, 0.447 -> 0.568 (0.500); with
  3 of 4, 0.633 -> 0.617 (0.750). The ledger helps find the one good patch but the review still rejects good patches
  when most are good.
- Spend from the +$30 so far: about $20.0.
