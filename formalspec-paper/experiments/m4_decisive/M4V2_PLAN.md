# M4 v2: frozen test-set run (pre-registered 2026-10-31, before any test-set result)

**Authorisation.** The user decided on 2026-10-31 to run the test set directly. LLM budget stays under the $35 cap ($7.77 spent).

**Question.** On unseen tasks and identical candidates, do differential behaviour probes judged by a checker improve patch ranking over the hybrid baseline of tests plus execution-free judge?

**Data.** `test_tasks.json`, 82 tasks (qutebrowser 36, openlibrary 32, ansible 14), SHA-256 `c010ac6169a5f279e8369f621576ec45471c096463fa70302e41fee36d171cf0`. Balanced pool only: 8 correct + 8 incorrect at seed 0, SWE-bench Pro V1 images. No test-set result existed when this was written: 0 of 82 tasks had a completed run. Leftovers from M4 v1 are 4 A4 generations and 1 Agentless generation, reused because they come from the same generators.

**Method E (frozen).** One probe script per task (m4/probes.py). Query the checker once on every stable probe that differs among the 16 candidates. PRESERVE probes with a non-exception base observation use the base output instead. A probe counts only if it passes at least one candidate and rejects at least one. Score = −(rejections). **F(E, J)** = within-task rank fusion with the judge J's p_correct. No parameter is fitted.

**Arms.** A2 Agentless n40, A3 n8, A4 ObliGate tests, J judge, E, F(A4, J), F(E, J). Blind oracle, VoI, and confidence tiers are excluded.

**Primary hypothesis.** F(E, J) − F(A4, J) within-task AUC, task-level bootstrap with 10,000 resamples:
- CI entirely above 0: CONFIRMED.
- CI includes 0: INCONCLUSIVE.
- CI entirely below 0: NOT CONFIRMED.

**Secondary.** Selection accuracy on 120 seeded 1-correct + 3-incorrect subsets (base 0.25). F(E, J) − J. F(E, J) − A2. A4 − A2, which is the original M4 question. All results per repository; task coverage of probe evidence.

**Exclusions and missing data.** If qutebrowser candidate timeouts exceed 20%, it is reported separately and excluded from primary (rule from PLAN.md). Tasks missing candidates or probes are counted and reported, not imputed. A candidate that does not apply or times out follows PLAN.md Clarifications. A task with no probe evidence stays in, and its F(E, J) follows J.

**One shot.** Results will not be used to change the method and rerun on these tasks. Any later variant is labelled exploratory.

**Known differences from dev.** Dev was 32/34 ansible, so dev estimates may not transfer. Dev openlibrary (n=2) showed lower F(E, J) than F(A4, J).

**Operational changes from M4 v1.** gen_repro container timeout 600 s → 1800 s, with a timeout counted as a broken attempt. Lean run without A6a and without stability repeats. These do not change the method.

**Guards.** Disk stop at 30 GB free, unchanged. Global budget stop at $35.

**Code frozen at (SHA-256 prefix):**
- `415a71db2c7e7016` m4/run_v2.py
- `ce6f8e9cbe99035f` m4/v2_eval.py
- `5bf3caa180db2073` m4/oracle.py
- `48f914a655803df0` m4/oracle_eval.py
- `3203badaae8cc95b` m4/probes.py
- `534ff791e427dc43` m4/llm_judge.py
- `7ca7b2539c2a035b` m4/driver.py
- `e9f1a6af94f9e66a` m4/runner.py
- `d5b5ba0b379d2371` m4/eval.py
- `875765c44721ee3c` m4/dev_adjudication_eval.py
- `a068250537c1fb9b` gen_repro.py

**Validation.** `v2_eval_on_dev.txt` reproduces the dev numbers: F(E, J) 0.713, F(A4, J) 0.633, A4 0.542, A2 0.500.

## Run log
- 2026-10-31 19:10: 2 tasks stopped on operational errors (API timeout; malformed JUnit XML during test generation), before any result was computed. Both are retried once with the same frozen code (`v2_retry.json`). No result had been read, and nothing about the method changed.
- 2026-11-02: execution finished at 80 of 82 tasks. The two tasks retried on 2026-10-31 failed again and are missing (qutebrowser `1a9e74`: API timeout; qutebrowser `c580eb`: malformed JUnit XML). Under this plan's missing-data rule they are counted and reported, not imputed, and not retried further. Judge, checker, and evaluation run once on the 80 tasks in `test_done.json`. No result had been computed when this was written.
- 2026-11-02: final result in `test_result.txt`: F(E, J) − F(A4, J) AUC −0.003 [−0.048, +0.041], INCONCLUSIVE, so the hypothesis is not confirmed. Post-hoc analyses are in `test_posthoc.txt` and `test_diagnosis_candidates.txt`. Total spend $17.45.
- 2026-11-02 correction: the 30 GB disk guard checked `/`, but Docker's data root is `/mnt/hdd/docker-data` on `/dev/sda1`. The guard therefore never protected the disk that images use, and running pulled images one at a time was unnecessary. No result is affected. Fixed on branch contract-v3; the tagged version is unchanged.
