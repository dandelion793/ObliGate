# Step 1 (offline, no LLM, no Docker): selective patch selection and objective-violation evidence
Frozen 2026-11-23 before computing. Development data only: DV = Verified 92 (Original + S4 probes, existing v2
verdicts, M7 judge J); DP = Pro test 80 (M4 + S4-Pro probes, official requirements, test judge; 1+3 subsets, 120 per
task). Fresh tasks (v3_frozen) are not read. Exploratory; any kept rule must be confirmed on fresh data.

## 1a Selective selection (risk-coverage)
Selector: the frozen F(E_union, J). Label-free confidence scores, fixed now:
- C1 fusion margin: fused score of the top candidate minus the second (ties -> 0).
- C2 evidence strength: number of informative verdicts (probe verdicts that separate candidates) on the task.
- C3 E-J agreement: 1 if the E-best set contains the J-best candidate, else 0; ties broken by C1.
Baselines: J-only selection with J margin as confidence; random confidence (expected curve).
Items: Verified = task; Pro = (task, subset), bootstrap over tasks.
Report: selective accuracy at coverage 100/75/50/25%, AURC (area under the risk-coverage curve, lower is better),
and accuracy at 50% coverage minus accuracy at 100% with a task-bootstrap 95% CI.
Promising if, on BOTH datasets, some fixed C gives accuracy@50% - accuracy@100% with CI above 0 and beats J-only@50%.

## 1b Objective-violation evidence (abstain otherwise)
A candidate is objectively rejected on a probe if the probe returns a value on the unchanged code (valid input) and on
at least one other candidate, but on this candidate raises a crash-type exception: TypeError, AttributeError,
NameError, UnboundLocalError, RecursionError, ImportError, ModuleNotFoundError, KeyError, IndexError,
ZeroDivisionError, AssertionError, TimeoutError — unless the exception type name occurs in the change request.
No LLM judgement involved. E_obj = -(objective rejections).
Report: rejection precision (share of rejected candidates that are incorrect) vs the pool's incorrect share; task
coverage; selection with E_obj alone (other ties at random) and Lex(E_obj, F(E_union,J)) vs F(E_union,J).
Promising if precision exceeds the incorrect share by >= 0.10 on both datasets and Lex(E_obj, F) - F >= 0 on both.

## Then
If either part is promising, step 2 (label-blind attribution + interpretation ensemble, ~$2) feeds abstention
signals; step 3 confirms a frozen selective method on the 38 unused fresh tasks (~$5).

## Result (2026-11-23; `results/selective_offline.txt`, `m4/selective_offline.py`) — neither part meets its rule
1a Selective selection:
- Pro: confidence C3 (E-J agreement) acc@50% 0.561 vs 0.392 at full coverage, +0.169 [+0.123, +0.213]; acc@25% 0.615;
  AURC 0.484 vs 0.581 for J-only (J-only acc@50% 0.414). C1 margin +0.054 [+0.025, +0.084]. C2 no gain.
- Verified: no confidence helps: acc@50% - acc@100% is C1 -0.054, C2 -0.026, C3 -0.049, J-margin -0.047 (all CIs
  include 0). Rule ("on BOTH datasets") FAILS. Selective confidence works only where requirements are explicit.
1b Objective-violation evidence:
- Verified: 5 rejections on 3/92 tasks (precision 0.60 vs incorrect share 0.45) - negligible coverage.
- Pro: 307 rejections on 19/80 tasks, precision 0.498 BELOW the pool's incorrect share 0.553; Lex(E_obj,F) - F
  -0.019 [-0.048, -0.000]. The earlier 0.841 (m4_probefilter, ansible dev, different rule) does not replicate. FAILS.
Per this plan, steps 2-3 of the selective line are not triggered by step 1.
