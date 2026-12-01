# Experiment A: layered diagnosis of the Verified probes (protocol v1.0)

Data: SWE-bench Verified, 92 contested tasks (TestGRAD N=4 pools), all 92 run, none missing or replaced.
Probe sets: Original (v2 prompt with generated ledger, S0q) and S4 (candidate-diff-targeted), Qwen-Plus.
Code: `m4/probe_trace.py` (line tracing), `m4/diag_a.py` (this analysis). No LLM calls. Checker = v2 checker.
Instrumented vs uninstrumented outputs agree on 6908/6932 (Original) and 6792/6804 (S4) candidate-probe pairs.

## Funnel (pooled over 92 tasks)

| | N_all | N_valid | N_reach | N_reach_diff | N_diff | N_judged | helpful / harmful |
|---|---|---|---|---|---|---|---|
| Original | 1733 | 1308 (75%) | 596 | 104 | 123 | 118 | 73 / 31 (70%) |
| S4 | 1701 | 1243 (73%) | 684 | 134 | 151 | 148 | 85 / 53 (62%) |

| Rate | Original | S4 |
|---|---|---|
| R_reach = N_reach / N_valid | 45.6% | 55.0% |
| R_diff\|reach = N_reach_diff / N_reach | 17.4% | 19.6% |
| R_judge\|diff = N_judged / N_diff | 95.9% | 98.0% |
| helpful share of judged | 70.2% | 61.6% |
| tasks with >= 1 valid differing probe | 28 / 92 | 38 / 92 |

Base-run outcome classes (Original / S4): returned 1182 / 1165; program exception 107 / 52; environment error
(e.g. Django settings not configured) 206 / 257; probe construction failure 238 / 227.

## S4 - Original, task-level paired bootstrap (10,000 resamples)
Two estimators are reported and they differ by construction: the funnel table above is **probe-weighted pooled**
(e.g. R_reach 45.6% -> 55.0%, +9.4 pp; R_diff|reach 17.4% -> 19.6%, +2.2 pp), whereas the differences below are
**task-weighted means of per-task rates** (each task counts once; tasks with a zero denominator in either set are
dropped, hence 76 and 47 tasks). Resampling unit for every CI is the task.
- R_reach +0.059 [+0.002, +0.118] (76 tasks with valid probes in both)
- R_diff|reach +0.084 [+0.013, +0.161] (47 tasks with reaching probes in both)
- task has a valid differing probe +0.109 [+0.022, +0.196] (92 tasks)
- Equal-count downsampling (per task, same number of valid probes from each set, 200 repeats): reach 550 vs 598,
  reach-and-differ 95 vs 121, differ 102 vs 130. S4's advantage is not a probe-count effect.

## Answer to the protocol question
Of valid probes, about half never execute a changed line (R_reach 46-55%). Of those that do, only 17-20% produce an
observable difference between candidates: **the largest loss is "reached but no behavioural difference"** (about
80% of reaching probes). Once outputs differ, the checker almost never abstains (96-98%) but is wrong 30-38% of
the time. So, in order of size: (1) reached-without-difference, (2) not reached, (3) wrong verdicts. About a quarter
of probes are invalid (environment or construction errors), mostly Django settings not configured.
S4 improves both reach and difference-given-reach significantly, at a cost in verdict precision.

## Wording for the paper
The automated support judgement in Experiment B is a cross-model independent review (Qwen-Plus and GLM-5.1), not
independent human validation.

## Deviations from the protocol
- The five JSON schemas referenced by the protocol were not available locally; outputs follow the protocol's file
  layout and field list (`results/verified_*.{jsonl,csv,json}`).
- Deleted lines: mapped to the new-file lines bracketing the deletion point. Reach counts function-body lines only.
- Outcome classes are by exception type (fixed in `diag_a.py` before running); a type named in the issue counts as an
  expected program exception.
