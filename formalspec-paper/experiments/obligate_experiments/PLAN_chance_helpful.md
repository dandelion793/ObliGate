# Chance-adjusted helpful-verdict rate (committed before output, 2026-11-30; offline, zero LLM calls)

Question: the paper calls Verified fresh's helpful-verdict rate "close to a coin flip". The chance level of "helpful"
(a verdict rejects a larger share of incorrect than of correct candidates) depends on the pool's composition, the number
of candidates a verdict rejects, and the output partition. Script `chance_helpful.py` -> `results/chance_helpful.{txt,json}`.

Verdicts: exactly the separating verdicts counted in Table 4 (per task and probe set, candidates of the evaluated pool with
an output; the verdict rejects some and accepts some). Helpful / harmful as in `v3_eval.score`.
Baselines, both exact expectations by enumeration, per verdict:
- B-size: the same number of candidates rejected, chosen uniformly among the candidates with an output.
- B-part: the same output partition and the same number of accepted output classes, accepted classes chosen uniformly.
Report per collection: observed helpful rate, expected rate under each baseline, excess = observed - expected with a
task-bootstrap 95% CI (10,000 resamples), and the same for harmful. Reading (fixed now): the paper may call verdicts on a
collection "close to chance" only if the excess CI under B-part includes 0; otherwise it reports the excess.

## Result (2026-11-30; `results/chance_helpful.{txt,json}`)
Observed helpful shares reproduce Table 4 (62/65/51/68%). Excess over the partition-preserving baseline: Pro +15.1 pp
[+5.8, +24.2], Verified dev +15.8 [+5.2, +25.5], Verified fresh +1.1 [-10.2, +13.3], DeepSWE +20.2 [+10.9, +28.1]
(size-preserving baseline: +10.0, +18.8, +5.2 [-8.1, +20.1], +18.7). By the rule above, "close to chance" applies to
Verified fresh only.
