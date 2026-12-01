# Filtering invalid probes (exploration, 2026-11-02)

**Status.** Exploratory, dev tasks only. The frozen study is unchanged. Test tasks are not used.

**Motivation.** The label audit's model pre-annotation (not yet human-reviewed) put 43–60% of false rejections on invalid probes: guessed APIs, mocks that break the code under test, and checks on source text. The checker then judges outputs that say nothing about behavior.

**Filters (fixed before any filtered result). No fitted parameter, no LLM.**
- **S (static).** Drop a probe whose source reads program text or internals (`getsource`, `__code__`, `co_names`, `__dataclass_`), or that uses mocks (`patch(`, `Mock(`, `MagicMock`).
- **O (output).** No rejection for a candidate whose output on that probe signals a failed call, not behavior: an exception of type ImportError, AttributeError, NameError, or TypeError, or a returned value containing one of those names or `not found`, `not_importable`, `missing`.
- **R (reach).** Drop a probe that executed no added line of any candidate. Lines are traced inside probes, in function bodies only (module-level execution does not count), mapped to each candidate's added lines. Needs one Docker rerun of dev candidates with tracing.

**Arms.** Each filter alone, S+O, and S+O+R, applied to E_checker with preservation evidence. No new LLM calls; checker verdicts are reused.

**Gate E (dev).**
- E1. S+O+R pooled rejection precision above unfiltered, paired bootstrap CI above 0.
- E2. F(E_filtered, J) − F(E_checker, J) mean ≥ −0.01.

**Known limits.** Dev is 32/34 ansible, and dev is already heavily used. Filter O also removes real breakages such as an import error caused by the patch. Passing Gate E justifies only a new pre-registration on unused tasks, not a claim.

## Result (2026-11-02): Gate E failed

Full output: `dev_result.txt`. Traced outputs matched the original run in all 3425 comparisons, and no trace reached the 400-line cap. Of 450 traced candidates, 449 were OK and 1 gave no output.

- E1 failed: S+O+R precision 0.750 vs 0.754, difference -0.004 [-0.064, +0.056].
- E2 failed: F(E_filtered, J) 0.665 vs 0.713, difference -0.048 [-0.094, -0.008].
- No single filter passes as a ranker: S 0.701, O 0.690, R 0.701, vs 0.713 unfiltered. S raised precision to 0.769, but no CI was computed for it.

**Why.** The rejections removed were about as precise as those kept, so filtering lost evidence without cleaning it: S 0.706, R 0.749, S+O+R 0.758. Rejections removed by O were the most precise, at 0.841: a call failure on a candidate is usually a real sign of a wrong patch.

**What this corrects.** The audit sampled only false rejections, so it could show what false rejections look like but not whether invalid-looking probes reject correct patches more often than other probes. On dev they do not, at least as these filters define them. The audit's 43-60% does not support "remove invalid probes", and "invalid probes are the main cause" should not go into the paper as an explanation.

**Limits.** Dev only, 32/34 ansible, and the filters are syntactic: a probe can be invalid in ways they do not catch. Test tasks were not used, and no LLM was called.
