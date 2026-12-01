# Consistency audit (2026-11-25; zero LLM cost)
Script: `leakfree_v2/m4/consistency_audit.py` -> `results/consistency_audit.{txt,json}`. Numbers below are from that output.

## A. Can DeepSWE be called a same-source independent check of Pro?
| Item | Pro (80 test tasks) | DeepSWE (33) | Verified-fresh (68) |
|---|---|---|---|
| Candidate source | SWEPatchTest v2 correct/incorrect lists, dedup (80/80 files identical to a fresh rescan) | same (33/33 identical) | SWE-bench Verified agent submissions, 4 per task |
| Label | SWEPatchTest label (benchmark verifier) | same | official resolved status |
| Agent provenance | not recorded in SWEPatchTest | not recorded | 4 named agents |
| Selection pool | balanced c0-7/w0-7; 120 seeded 1+3 subsets | identical procedure | natural composition, k=1/2/3 on 13/17/38 tasks |
| Repos | 3 (max 34 tasks/repo) | 28 (max 2) | 11 (django 30) |
| Patch size, lines (median correct / incorrect) | 66 / 98 | 904 / 879 | 12 / 26 |
| Requirement input to probes | given requirements + interface (80/80) | none: issue text only | generated requirements (gen_requirements) |
| Probe sets | generic + diff, diff prompt capped at 2500 chars per candidate (up to 22 candidates), ~20 probes/set | same (2500) | same prompts, cap 6000 (4 candidates; default) |
| Checker / review | oracle.py --checker-only / llm_judge.py, Qwen-Plus | same | same |
Duplicates: 0 problem-statement pairs with token Jaccard >= 0.6 within or across collections; no repo shared between
any two collections; 0 tasks with a patch labelled both correct and incorrect.
Code version: the Pro generic probes/checker (Oct 29-Nov 2) predate two edits to probes.py/oracle.py on Nov 4; both are
operational (per-image docker check; SyntaxError guard returning no observations), not method changes.

Correction (same day): the first version of this table said the Verified diff cap was the same; it is 6000 (the
probes_v3 default, used on Verified dev and fresh), against 2500 on Pro and DeepSWE.

Verdict: DeepSWE is a same-source, same-construction, same-code independent check (no shared task or repo), with two
differences that must be stated: (1) the requirement input differs (Pro given, DeepSWE none, Verified generated;
the Pro ablation found issue-only >= generated, so this is not neutral); (2) DeepSWE tasks are feature-scale (patches
~10x larger than Pro). Agent distribution cannot be verified (SWEPatchTest has no provenance field). Wording to use:
"same candidate source and construction", not "same distribution".

## B. Unified cost (Verified fresh, the only setting where TestGRAD ran; Qwen-Plus at $0.40/$1.20 per M tokens)
| Per task | ObliGate F(E_union,J) (n=68) | TestGRAD reimpl (n=52) |
|---|---|---|
| Probe/test generation tokens (prompt) | 23,457 | 170,542 (all agent steps) |
| Total LLM tokens (prompt / completion) | 98,925 / 8,861 | 170,542 / 13,405 (incl. its checker) |
| Of which requirement ledger | 53,585 / 1,619 | - |
| Dollar cost | $0.050 | $0.084 |
| Executions | 10 container runs (base + 4 candidates, x2 sets), each ~20 probes | 24.5 test runs |
| Wall clock | not instrumented | 489 s |
Context selection is under 1k tokens/task (DeepSWE setup log: 31k tokens for 33 tasks). The earlier "about 7x cheaper"
compared ObliGate probe generation alone with all of TestGRAD; end to end the ratio is about 1.7x in dollars and
1.7x in prompt tokens. DeepSWE end to end (no ledger): $1.70 / 33 = $0.052 per task (review dominates with large patches).

## C. Correction found by the audit
TestGRAD's spend file (`v3_frozen/testgrad/spend.json`) is cumulative across the pilot and rest38 runs, so its $4.50
cap stopped rest38 after $2.10 of new spend, not $4.50 (per-task records: pilot $2.39, rest $2.10, sum $4.49 = the
file's $4.50). The earlier "$0.20/task on rest38" was wrong; per completed task it is ~$0.08 in both parts.

## Correction (2026-11-26): Verified dev vs Verified fresh repositories
The original audit compared repositories only across Pro, DeepSWE and Verified fresh. Addendum `repo_overlap_verified.py`:
Verified dev and fresh share 0 tasks but all 10 repositories of Verified dev; 67/68 fresh tasks are in those repositories;
max issue token Jaccard dev-fresh 0.28. The paper now states that Verified fresh is new in tasks and agents, not repositories.
Cost on the 52 common tasks (`cost_common52.py`): ObliGate $0.0505 vs TestGRAD $0.0843 per task (ratio 1.67).
