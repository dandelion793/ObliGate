# Cross-method replication (A), composition-induced ranking reversal (B), stronger-model pilot (C)

Status: committed before any output (2026-11-30). The paper v5.5 and all earlier gates and conclusions are frozen.
A and B are offline (zero LLM calls). C spends at most $2 (user approval 2026-11-30); no full run without new approval.
Scripts: `m4/crossmethod.py` (A, B) -> `results/crossmethod.{txt,json}`; `m4/pilot_models.py` (C) ->
`results/pilot_models.{txt,json}`. Everything here is exploratory with respect to the frozen method; the hypotheses below
are the confirmation criteria for *this* replication, fixed now.

## A. Cross-evidence-source replication on TestGRAD (Protocol B; native rule reported as Protocol C)
Data: stored TestGRAD (our reimplementation) runs: Pro 80 (`m6_testgrad_pro/test`, balanced pool c0-c7/w0-w7),
Verified dev 92 (`m6_testgrad_pro/verified`), Verified fresh 52 completed tasks (`v3_frozen/pooled68/testgrad`).
ObliGate is recomputed on exactly the same tasks and pools (Verified fresh: the 52 only). J is the same Qwen review for
both evidence sources. DeepSWE has no TestGRAD run and is excluded from A.

Evidence semantics (fixed now). TestGRAD stops at the first step whose suite has a differential node and calls its checker
once on up to 15 differential nodes of that final suite; earlier steps have no differential node and no verdict. Hence
the evidence is the final suite only; there are no repeated tests across rounds and test replacement/deletion is already
reflected in the final suite. A unit = one node with checker verdict PASS or FAIL (UNSURE dropped). An OK candidate
*matches* if (PASS and its node outcome is PASS) or (FAIL and the outcome is not PASS), exactly as TestGRAD's scorer, so
execution errors and missing nodes count as "not passed". Rejected set = OK candidates that do not match. Candidates whose
patch failed to apply or timed out (status not OK) get no TestGRAD score and rank last natively; to reproduce that, they
are placed in the rejected set of every unit. Sanity check: per candidate, (#units - rejections) must equal the stored
native score for OK candidates, and native accuracy (rule R1) must equal the stored TestGRAD accuracy (Pro 0.268,
Verified dev 0.581, Verified fresh 0.595 on 52); otherwise stop and fix.

Analyses (TestGRAD and ObliGate side by side, matched tasks):
- A1 discrimination vs accuracy: share of pools with >= 1 separating unit; accuracy of J alone and with all units under
  R1 (native-equivalent), R3, R4, R6; delta vs J with task-bootstrap CI.
- A2 utility decomposition: every unit added alone to the J-only state under R3 (and R4, R6): correct / false / mixed,
  selection-changing count, mean effect, P(leader correct | false flip), P(leader wrong | correct flip), share of correct
  eliminations that change nothing.
- A3 break-even q* (random / leader placement, uniform leader tie-break, as `comp_reliability_x2.py`) with decision states
  from TestGRAD units: Pro recomposition (tasks with >= 3 correct and >= 3 incorrect in the TestGRAD pool, 20 pools per k,
  units recomputed within each pool) and Verified natural pools; rules R1, R3, R4.
- A4 recoverability: R1-R7, G1s, exact G2x, exact E-only subset, G3, G4x; B* (best observed rule); recoverability =
  (best fixed rule over the collection - R3) / (G4x - R3).
- A5 budget-utility: (a) TestGRAD iterations: share of tasks with evidence and native accuracy if stopped after step t,
  t = 1..8 (a task without evidence by step t ties); (b) units replayed in random order from the J-only state (10 seeds),
  accuracy at 0, 20, ..., 100% of units, redundant share, beneficial/harmful mass.
Replication criteria (a finding replicates on TestGRAD if, on at least 2 of the 3 collections):
- H1: adding all units to J (R3) does not raise accuracy with a CI above 0.
- H2: under R3, R4 and R6, P(leader correct | selection-changing false elimination) >= 0.5 and
  P(leader wrong | selection-changing correct elimination) >= 0.5 (pooled within the collection; collections with < 3
  such flips are not counted); and on the two Verified collections >= 80% of correct eliminations change nothing.
- H3: q* (random placement) falls from k=1 to k=3 under R1, R3, R4 (point estimates; evaluated on Pro, Verified dev,
  Verified fresh where the k-stratum has >= 5 tasks).
- H4: G2x - B* >= 3 pp and recoverability < 25%.

## B. Composition-induced ranking reversal (Pro, same tasks, same evidence)
Tasks: the Pro tasks with >= 3 correct and >= 3 incorrect candidates in the balanced pool (63) that also have a TestGRAD
run. Pools: 20 per k in {1,2,3} as in RQ3 (seed `comp-{t}`); units recomputed within each pool for both evidence sources.
Selectors (13): ObliGate evidence under R1-R7, E_generic and F(E_generic, J); TestGRAD evidence under R1, R3, R4, R6.
R2 (J) appears once. Rules that share evidence are dependent variants, not independent methods; results are also given
by family (evidence source x rule).
Per k: accuracy per selector (task mean of pool means). Rankings compared with Kendall tau-b (k1-k2, k2-k3, k1-k3).
For every selector pair (A, B), d_k = A_A(k) - A_B(k) with paired task-bootstrap CI (10,000 resamples) and interaction
I = d_1 - d_3 with CI. Reversal levels between k=1 and k=3: numerical (sign(d_1) != sign(d_3)); meaningful (also
|d_1| >= 3 pp and |d_3| >= 3 pp); robust (meaningful, and both CIs exclude 0).
Regret: s*_k = argmax_s A_s(k); R(k -> k') = max_s A_s(k') - A_{s*_k}(k'), descriptive; and 5-fold task cross-validated
(choose s* on training tasks at k, measure regret on held-out tasks at k'), seeds `cv-{i}`.
Decision (fixed now): composition-aware evaluation becomes a core contribution only if >= 2 selector pairs show a robust
reversal, or cross-validated regret >= 3 pp for some k -> k' with CI above 0. Otherwise it stays a secondary observation
and the paper keeps its current RQ3; small reversals are not interpreted.

## C. Stronger-model feasibility pilot (<= $2)
Model: one OpenAI model (different family from Qwen-Plus), chosen as the strongest model available to the key at run time
and recorded; temperature 0 where supported. Tasks: 5 Verified dev tasks chosen by this rule: sort tasks by instance id;
take the first task with natural k = 1, the first with k = 2, the first with k = 3 among tasks with >= 2 checker-queried
probes, then the first two further tasks whose E and J top candidates differ. This is a diagnostic stratified sample, not
a representative one. M1: rerun only the checker prompts (identical prompts to the stored ones) for both probe sets.
M2: rerun only the review prompts. M3: offline fusion of M1 and M2. Hard stop: a running cost counter at the model's
published price stops all calls at $2 total; if the price cannot be determined, the counter assumes $15 / $60 per million
prompt / completion tokens. Report: calls and tokens per task, cost, format failures, share of checker verdicts that
change, change in review ranking, selection changes, and the projected cost of 40-60 tasks. Accuracy on 5 tasks is not
interpreted.

## Amendment C1 (2026-11-30, before any pilot call)
The OpenAI key is expired (401), so no OpenAI model can be used. The pilot uses **DeepSeek-V4-Pro** (`deepseek-v4-pro`,
a different model family, served through the same DashScope endpoint as Qwen-Plus). Its price is not recorded locally, so
the hard stop uses the conservative counter ($15 / $60 per million prompt / completion tokens, reasoning tokens included
as completion). max_tokens is raised to 8,000 for both prompts so that a reasoning model is not truncated; prompts are
otherwise byte-identical to the stored Qwen-Plus runs (same `oracle.query` / `llm_judge.judge` code with
VERIFIED=1 and the M7 generated requirements). Outputs go to new files only.

## Result C (2026-11-30; `results/pilot_models.{txt,json}`, `pilot_models_m1.jsonl`, `pilot_models_m2.jsonl`)
DeepSeek-V4-Pro, 19 calls, 28.9k prompt / 28.7k completion tokens (completion ~ prompt: reasoning tokens dominate).
The conservative counter ($15/$60 per M) reached the $2 cap during M2, so M2 covers 3 of 5 tasks (12 reviews); the
M2/M3 accuracies printed for astropy-14598 and django-11141 use the 0.5 default for missing reviews and are void.
Actual spend is the provider bill for these tokens (not known locally; at the conservative rate it is $2.15, the true
price is lower). M1: 7 checker calls, accepted set changed on 3/7, no empty acceptance, no format failure. Projection at
the conservative rate: 3.8 calls and $0.43 per task -> 40 tasks $17, 60 tasks $26 (upper estimate). Accuracy on these
tasks is not interpreted.

## Results A and B (2026-11-30; `results/crossmethod.{txt,json}`)
Sanity: TestGRAD units reproduce every stored native score (0 mismatches) and native accuracy exactly (Pro 0.268,
Verified dev 0.581, Verified fresh 0.595 on 52).
- H1 REPLICATES (3/3): adding all TestGRAD units to J under R3 changes accuracy by -1.3 [-5.3, +2.4] (Pro),
  +2.1 [-2.6, +6.7] (Verified dev), -0.6 [-3.8, +1.9] (Verified fresh); native TestGRAD (R1) is 8.2 pp below J on Pro
  [-14.6, -1.6]. TestGRAD separates candidates in 42% / 23% / 27% of pools.
- H2 PARTIAL: leader asymmetry replicates (P(leader correct | selection-changing false elimination) 0.65 / 1.00 /
  0.60-0.67 under R3/R4/R6; P(leader wrong | selection-changing correct elimination) 0.83 / 0.74 on Pro / Verified dev,
  Verified fresh has 1 such flip and is not counted). The redundancy conjunct fails: correct eliminations change nothing in
  66% (Verified dev) and 88% (Verified fresh) of cases, below 80% on Verified dev. (Base here is J-only, not the
  generic-evidence base of the paper's Table 6; ObliGate on the same base: 60% / 54%.)
- H3 REPLICATES (3/3): q* (random placement) falls from k=1 to k=3 under R1, R3, R4 on all three collections
  (e.g., Pro R3 0.79 -> 0.52 -> <0.3; Verified dev R3 >0.9 -> 0.57 -> <0.3).
- H4 NOT REPLICATED (1/3): G2x - B* = +6.2 pp (Pro, recoverability 8%), +1.6 (Verified dev), -8.0 (Verified fresh).
  TestGRAD evidence is too sparse on Verified for evidence-selection headroom; fusion/joint headroom stays large
  (G4x - B*: +15.4, +17.3, +12.6 pp).
- A5: TestGRAD iterations raise coverage (Pro 15% -> 52% of tasks with evidence) without raising native accuracy
  (0.253 -> 0.268); on Verified fresh accuracy peaks at step 3 (0.614) and ends at 0.595. Replaying units from the J-only
  state lowers accuracy on Pro (0.350 -> 0.336) and Verified fresh (0.505 -> 0.498), raises it on Verified dev.
- B: 13 selectors on 63 Pro tasks. Kendall tau-b k1-k2 0.89, k2-k3 0.82, k1-k3 0.71. 11 numerical reversals, 0 meaningful,
  0 robust; 22 of 78 pairs have an interaction CI excluding 0 (gaps shrink as k grows, e.g., ObliGate R4 vs TestGRAD R1
  +13.8 -> +6.6 pp, I = +7.2 [+2.2, +12.1]). The best selector is the same at every k (descriptive regret 0); 5-fold CV
  regret at most +2.6 pp [+0.9, +4.6] (1 -> 3). DECISION B: not a core contribution (no robust reversal, CV regret < 3 pp);
  composition compresses selector differences but does not reorder them.
