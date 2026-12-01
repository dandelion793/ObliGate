# ObliGate v3: step-by-step redesign with an ablation trail (written 2026-11-08, before any v3 output)

**Baseline (archived).** ObliGate v2, code tag `obligate-v2-archive` (leakfree_v2 commit 3179c1e), results M4-M8.

**Direction (user, 2026-11-08).** First make probe verdicts accurate and judge only decidable behaviour; then aim
probes at candidate disagreement to cover more tasks. Change one thing per step; every step stays switchable so that
the final table is an ablation.

**Data status.** All 116 eligible Pro tasks and the 92 contested Verified tasks were used before. Every number here
is development evidence on used tasks; no claim rests on it. A frozen v3 needs fresh tasks before any claim.

## Development sets (fixed)
- **D-V7:** Verified 92 contested, Qwen-Plus probes from M5 (`m5_verified/run`), generated requirements from M7.
- **D-V8:** Verified 92 contested, GLM-5.1 probes from M8 (`m8_glm_verified/run`), generated requirements from M8.
- **D-P:** Pro 80 test tasks (`m4_decisive/run`), official requirements, 120 subsets of 1 correct + 3 incorrect.
Steps 1-3 reuse these probe outputs (no new probes, no Docker). Checker/review calls use Qwen-Plus, temperature 0.

## Steps
- **S0 (v2).** Frozen checker: sees distinct outputs, must name at least one acceptable; preservation = base output.
- **S1. Decidability-gated checker.** The checker sees the change request verbatim, the ledger (marked as generated
  where it is), the probe, the base result, and the distinct results in random order without counts. It must name
  the property the results differ on, quote verbatim the sentence(s) of the change request that determine it, and
  only then list the acceptable results; otherwise answer "undetermined". A verdict counts only if the quote is found
  verbatim (whitespace and case normalised, at least 15 characters) in the quotable text: the problem statement for
  Verified (generated ledgers are not quotable); problem statement + requirements + interface for Pro (official).
- **S2. Base-consistency gate.** For a probe tagged with an obligation, a verdict that accepts the base (unchanged)
  result while rejecting some candidate is treated as undetermined (the obligation asks for a change).
  Automatic PRESERVE verdicts are kept only when the base result is not an exception (unchanged from v2).
- **S3. Abstention-aware aggregation.** E first; ties broken by J (Lex(E,J)) instead of rank-averaging E with J.
  Variant S3c adds behavioural consensus before J (Lex(E, Cons, J)).
- **S4. Disagreement-targeted probes (coverage).** Only after S1-S3; needs new probe generation and Docker runs.
  Specified separately before it runs, with a cost estimate for the user.

## Metrics
Per dev set: verdict quality on informative probes (helpful / harmful: rejects incorrect vs correct candidates at a
higher rate), coverage (tasks with >= 1 counted verdict), selection accuracy of E alone and of the aggregation
(Verified: contested accuracy; Pro: subset accuracy), paired bootstrap vs the previous step (10,000, seed 0).

## Keep rule (fixed now)
A step is kept if, on both Verified dev sets, the paired change of the target metric vs the previous step has a mean
above 0, and on D-P its mean is not below -0.01. Target metric: S1/S2 -> E alone; S3 -> the aggregation.
Kept or not, every step stays in the ablation table. Passing says only "worth carrying forward", not "works".

## Budget
S1 checker calls with Qwen-Plus on about 130 + 200 + 600 varying probes: estimated < $1. Within the remaining
approved total (~$29). S4 needs its own estimate and user confirmation.

## Result S1-S3 (2026-11-08; `ablation_s0_s3.txt`; checker spend $0.63)
Verdict quality (helpful share of informative verdicts) S0 -> S1: D-V7 68% -> 76%, D-V8 60% -> 64%, D-P 62% -> 58%.
Coverage (tasks with counted evidence) S0 -> S1: 28 -> 20, 49 -> 30, 61 -> 48. On Pro the checker claimed
"determined" for 426/534 probes but only 186 quotes were verbatim.
- **S1: not kept.** E change: D-V7 +0.003 [-0.049, +0.054], D-V8 -0.014 [-0.064, +0.038], D-P -0.034 [-0.080, +0.011].
- **S2 (on S1): not kept.** D-V7 +0.000, D-V8 +0.005, D-P -0.002 (mean not above 0 on D-V7).
- **S3 on S0 (the last kept step): not kept.** Lex(E,J) - F(E,J): D-V7 +0.030, D-V8 +0.019, D-P -0.011 (below -0.01).
  S3c Lex(E,Cons,J) - F(E,J): +0.035, +0.027, -0.021.
Reading: quote-gating removes about half the verdicts but barely raises their accuracy; the remaining errors are
not mainly judgments of undetermined behaviour. Carried forward: S0 (v2). All steps stay in the ablation table.

## Step S1' (scenario probes), written 2026-11-08 before any S1' output
From DIAGNOSIS.md: most wrong verdicts come from what is probed, not from the checker.
- **Change (one):** the probe-generation prompt. S1' probes must reproduce the change request's own scenario: start
  from the request's code example (or, without one, the scenario it describes), allow only small variants of that
  example, call only the entry points the user calls in the request, never private functions, source inspection, or
  mocks of the project's code, and return the user-visible outcome the request talks about. No inputs the request
  does not discuss. Same harness, context, ledger and probe count range as v2 otherwise.
- **Control S0q:** the v2 probe prompt, regenerated now with the same model and the same inputs, so that the only
  difference is the prompt (the M5 probes were generated without a ledger).
- **Inputs (both):** Qwen-Plus, M7 generated ledgers, M5 contexts and candidates; checker = v2 checker
  (`oracle.py --checker-only`); review J = M7 judge.
- **Order:** Verified 92 first. Pro (80 tasks, 16 candidates) only if S1' passes on Verified.
- **Keep rule (Verified part):** E(S1') - E(S0q) mean > 0, paired over 92 tasks. Also reported: verdict helpful share,
  tasks with evidence, F(E,J), share of probes whose outcome differs between base and candidates.
- **Budget:** ~$1.5 (two probe sets + two checker runs); Docker only for probe execution.
- Smoke (2026-11-08, before the full run; no labels or accuracy looked at): the first scenario prompt still let the
  generator call internal functions named in the ledger and fake the environment (sphinx-9258). The prompt was
  tightened (no internal names from the ledger unless the user calls them; no fake objects; run builds/commands for
  real in a temporary directory). The tightened prompt is final; smoke outputs kept in `smoke_scenario_v0_sphinx9258`.

### S1' result (2026-11-08) — NOT KEPT
Verified 92, both probe sets complete (`s1p_result.txt`, `m4/s1p_eval.py`):

| | probes | varying | base raised | informative verdicts | helpful share | tasks w/ evidence | E | F(E,J) | Lex(E,J) |
|---|---|---|---|---|---|---|---|---|---|
| S0q (v2 prompt, regenerated) | 1733 | 123 (7.1%) | 32% | 118 | 70% (73/31) | 29 | 0.572 | 0.593 | 0.599 |
| S1' (scenario prompt) | 1033 | 79 (7.6%) | 39% | 65 | 57% (32/24) | 19 | 0.561 | 0.579 | 0.582 |

Paired S1' - S0q: E -0.011 [-0.066, +0.048]; F(E,J) -0.014 [-0.060, +0.032]; Lex(E,J) -0.017 [-0.080, +0.046].
Keep rule FAIL. Pro run skipped per plan. Scenario probes are fewer, raise more often on base, and their verdicts are
less often helpful; the "scenario proxy" signal from DIAGNOSIS.md did not transfer to a generation-time constraint.
Checker spend: $0.10; probe-generation spend not logged separately (within the ~$1.5 budget estimate).

## Step S4 (disagreement-targeted probes), written 2026-11-08 before any S4 output; approved by user (~$1-1.5)
- **Change (one):** the probe generator also sees the candidate patches (non-test files only, each truncated to 6000
  characters, shuffled, labelled A-D; correctness never shown). It must first list where the patches would behave
  differently, then write probes that drive those differences through the user's public entry points. Probes may use
  only names that exist in the unchanged code or are named in the change request (no helper introduced by one
  patch only). Otherwise the v2 prompt (S0q) unchanged: same model (Qwen-Plus), M7 ledgers, contexts, harness,
  12-20 probes, 3-5 PRESERVE probes.
- **Control:** S0q (`run_generic`, `oracle_generic.jsonl`), already run; no new control spend.
- **Checker / review:** v2 checker (`verified_main.py oracle --checker-only`), M7 judge J.
- **Keep rule (Verified 92, both must hold):** paired mean E(S4) - E(S0q) > 0, AND tasks with evidence > 29.
  Also reported: F(E,J), Lex(E,J), helpful share, varying share, and the share of varying probes that raise on some
  candidates but not others with an AttributeError/ImportError/NameError (risk: probes tailored to one patch).
- **Then:** Pro (80 tasks, 16-candidate pools) only if S4 passes; separate cost estimate first.

### S4 result (2026-11-08) — KEPT on Verified (weak); Pro pending
Verified 92 (`s4_result.txt`, `m4/s4_eval.py`):

| | probes | varying | base raised | informative verdicts | helpful share | tasks w/ evidence | name-error varying | E | F(E,J) | Lex(E,J) |
|---|---|---|---|---|---|---|---|---|---|---|
| S0q (v2 prompt) | 1733 | 123 (7.1%) | 32% | 118 | 70% (73/31) | 29 | 13 | 0.572 | 0.593 | 0.599 |
| S4 (diff-targeted) | 1701 | 151 (8.9%) | 32% | 148 | 62% (85/53) | 39 | 7 | 0.584 | 0.603 | 0.608 |

Paired S4 - S0q: E +0.013 [-0.046, +0.074]; F(E,J) +0.010 [-0.033, +0.053]; Lex(E,J) +0.009 [-0.043, +0.063].
Keep rule PASS (E +0.013 > 0, evidence 39 > 29), but every CI includes 0: coverage up, verdict precision down.
Spend: probe generation $0.83, checker $0.07.

## Step S4 on Pro, written 2026-11-10 before any S4-Pro output; approved by user
- **Data:** Pro test 80 tasks (`m4_decisive/test_done.json`), official requirements/interface, Qwen-Plus.
- **Control:** M4 v2 probes and checker verdicts (`m4_decisive/run`, `test_oracle.jsonl`): same v2 prompt with the
  official ledger, so no regeneration. Review J: `test_judge.jsonl`.
- **Only deviation from S4-Verified:** up to 16 candidate patches are shown, so each is truncated to 2500 characters
  (env `S4_CAP=2500`) instead of 6000. Same shuffling/lettering (A-P), test files removed, labels never shown.
- **Scoring:** as D-P in `v3_eval.py`: balanced pool c0-7/w0-7, 120 seeded 1-correct+3-incorrect subsets per task.
- **Keep rule (Pro, both must hold):** paired mean E(S4) - E(S0) > 0 over the 80 tasks, AND tasks with evidence
  greater than the control's. Also reported: F(E,J) (M4 headline 0.376), Lex(E,J), helpful share, name-error probes.
- **Cost estimate:** probe generation ~$1.0, checker ~$1.0-1.3 (control checker was $0.96 for 534 probes).

### S4 Pro result (2026-11-10) — keep rule FAIL
Pro test 80 (`s4_pro_result.txt`, `m4/s4_pro_eval.py`), 1+3 subsets:

| | probes | varying | base raised | informative verdicts | helpful share | tasks w/ evidence | name-error varying | E | F(E,J) | Lex(E,J) |
|---|---|---|---|---|---|---|---|---|---|---|
| S0 (M4 v2 probes) | 1602 | 610 (38.1%) | 18% | 575 | 62% (335/201) | 61 | 101 | 0.305 | 0.376 | 0.365 |
| S4 (diff-targeted) | 1581 | 645 (40.8%) | 27% | 615 | 61% (352/223) | 60 | 78 | 0.338 | 0.368 | 0.371 |

Paired S4 - S0: E +0.033 [-0.028, +0.098]; F(E,J) -0.009 [-0.066, +0.047]; Lex(E,J) +0.006 [-0.059, +0.073].
Keep rule FAIL (E > 0 holds, but evidence 60 is not > 61). Coverage on Pro was already near its ceiling; E alone
improves but the gain disappears once fused with J. Spend: probe generation $1.05, checker $0.31.
Overall S4: coverage gain on Verified (29 -> 39) does not carry to Pro; no fused arm improves on either dataset
beyond noise. S4 is not adopted into the frozen method.

### Post-hoc (2026-11-10, NOT pre-registered; used tasks; exploratory only): union of probe sets
`posthoc_union.py`: E summed over two probe sets, same checker verdicts, J unchanged.
- Verified: control+S4 F(E,J) 0.612 vs control 0.593 (+0.019 [+0.000, +0.043]), evidence 42 vs 29.
  Count control: control + M5 generic probes F(E,J) 0.578 (-0.015 [-0.046, +0.007]); all three 0.582.
- Pro: control+S4 F(E,J) 0.392 vs 0.376 (+0.016 [-0.019, +0.052]), E 0.341 vs 0.305 (+0.036 [-0.006, +0.080]), evidence 66 vs 61.
Same direction on both datasets, and not explained by probe count alone (on Verified). Candidate for a frozen v3:
generic + diff-targeted probes -> v2 checker -> summed E -> F(E,J) with requirement-ledger review. Needs fresh data.

## Directions 1-3 (user proposal, 2026-11-12): what is new vs already tested
Checked against old records before running anything:
- D1 MUST assertions / contract-before-outputs = already tested: A4 requirement tests (Pro 0.308 < E), Stage B blind
  oracle (lost to checker on dev), m4_contract (precision 0.698 vs checker 0.758, Gate D FAIL). Not rerun.
  New part: RELATIONAL (metamorphic) contracts.
- D3 rule gate "E first, J only when E cannot separate" = S3 Lex(E,J), failed on Pro. New part: per-task feature
  gates and a learned gate.
- D2 reach/diff/judged decomposition and counterexample search are new (m4_probefilter traced reach only as a filter).

### D3 offline (2026-11-12; rules fixed in `m4/gating_offline.py` before running; dev data only; exploratory)
`gating_offline.txt`. Union probes, F(E,J) baseline: DV 0.612, DP 0.392.
G1 explicit-expected-behaviour gate DV +0.003, DP +0.000; G2 J-confidence gate +0.000 both (spread always >= 0.5);
G3 E-strength gate DV -0.006, DP -0.014; learned gate (logistic, leave-one-dataset-out) DV -0.028, DP +0.007.
No gate improves on plain F(E,J) on development data. (One coding slip fixed before reading: Pro tasks were first
not marked as explicit; corrected to the intended rule "Pro requirements are explicit".)

### D2 diagnostic: line tracing of existing Verified probes (no LLM), `m4/probe_trace.py` (VERIFIED), `m4/reach_eval.py`
