# Contract checking for probe evidence (exploration, started 2026-11-02)

**Status.** Exploratory. The frozen study (tag `m4v2-final`, snapshot `experiments/snapshots/m4v2_20261102`) is not changed, and no result here alters its verdict. `experiments/m4_decisive/run` is read only.

**Motivation.** On the test set, probes exposed differences, but the checker's rejections were barely above the base rate (0.579 vs. 0.55 incorrect). The checker picks among outputs it can see. The hypothesis is that judging against a contract written *before* seeing any output, grounded in the issue and the repository's conventions, gives more trustworthy rejections.

**Relation to the blind oracle.** Stage B's blind oracle also derived expectations without outputs, and it lost to the checker on dev. It answered probe by probe from the task text alone. This method differs in three ways, and those are what is under test:
1. One task-level contract, shared by all probes.
2. Repository evidence: source, nearby tests, and callers.
3. Every clause cites its basis, and unspecified behavior is listed so that it is not judged.

**Method.**
1. *Contract.* One LLM call per task, seeing the task text, requirements, up to 4 source files, up to 3 existing test files, and callers of grounded symbols. It sees no candidate patch and no probe output. It returns clauses, each with a statement, a kind (`mandated` by the request, or `conventional` with at least two quoted repository examples), and a basis, plus a list of behavior left open.
2. *Compile.* For each differing probe, three independent LLM samples (temperature 0.5) see the contract, probe source, and base observation, and no candidate output. Each returns the clauses that determine the result and a boolean expression over `v` and `exc`, or "not determined".
3. *Check.* The expressions are evaluated deterministically by the whitelisted evaluator. A verdict is trusted only if all three samples determine it and agree. Preservation evidence is unchanged.

**Blindness limit.** Which probes are queried depends on candidate outputs (only differing probes), as in Stage B. The verdict logic does not.

**Metrics.** As Stage B: rejection precision, answer rate, task coverage, within-task AUC, selection accuracy. E_c = −(contract + preservation rejections).

**Gate D (dev, fixed before any contract output).** Dev is 32/34 ansible, where the checker already did well, so this gate only asks whether the method is viable:
- D1. Pooled rejection precision above the checker's on dev, with paired bootstrap CI above 0.
- D2. At least one trusted rejection on at least 50% of the tasks where the checker has evidence.
- D3. F(E_c, J) − F(E_checker, J) has a mean of at least −0.01.

**Step 2 (only if Gate D passes).** The same method runs on the 80 test tasks, because the failure to explain is there: precision by repository against the incorrect share, and F(E_c, J) against F(A4, J) and J. These tasks have been seen, so **this cannot confirm anything**; it is exploration that may justify a new pre-registration on unused tasks.

**Budget.** About $3–4 within the $35 cap ($17.45 spent). Spend is recorded in this folder.

## Result on dev (2026-11-02; output in `dev_result.txt`, spend $0.64, total $18.09 of $35)

| Quantity | Contract | Checker |
|---|---|---|
| Pooled rejection precision | 0.698 (n=398) | 0.758 (n=1056) |
| Tasks with a rejection | 17 of 34 | 25 of 34 |
| Probe evidence alone, AUC | 0.542 | 0.656 |
| Fused with J, AUC | 0.648 | 0.713 |

**Gate D: FAIL.** D1 failed (precision −0.059 [−0.160, +0.062]). D2 passed (68%). D3 failed (F(Ec, J) − F(Echk, J) −0.064 [−0.125, −0.012]). Step 2 does not run; the user also asked not to run the test tasks.

**Diagnosis.**
- Contracts averaged 8.9 clauses and 5.6 open items; 55 of 301 clauses were conventional.
- Of 224 probes, 107 were not determined by any sample, 84 had a trusted verdict, and 62 split the candidates.
- 53 expressions were refused by the whitelist.
- Repository conventions rarely decided anything: 28 of 398 rejections (precision 0.68), against 0.70 for mandated clauses.
- False rejections seen include compile-step errors about the probe's context rather than the contract, e.g. an expected CPU count of 0 for a probe that reads the real host's cores (the output was 64).

**Base-rate correction.** Incorrect candidates are 0.604 of the dev balanced pool, not 0.5 as earlier notes assumed, because correct pools are often smaller. Checker lift over base rate is therefore +0.154 on dev and about +0.03 on test.
