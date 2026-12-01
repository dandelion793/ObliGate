# Per-requirement violation review (exploration, 2026-11-03)

**Status.** Exploratory, on the 66 openlibrary and qutebrowser tasks of the used test set. It changes no frozen result. Fully automated. Code: `m4/violation_review.py`, `m4/violation_eval.py`, commit 0522826, fixed before any result.

**Why.** The ceiling analysis found most incorrect patches violate something determinable, often stated, while the frozen review missed many. The frozen review judges all requirements in one call and rarely says VIOLATED (24% of incorrect vs 19% of correct candidates).

**Method.** One Qwen-Plus call (temperature 0) per candidate and requirement. The prompt is skeptical, and a violation must be cited:
- CONTRADICTION quotes a diff line, verified to exist in the diff;
- OMISSION quotes the requirement, verified to be in it, with no identifier of the quote in the patch's added lines.
V = −(verified violations). Fused with the frozen review J by the same rank fusion.

**Splitter defect found.** The frozen splitter left JSON-quoted requirement text as one item on 24 of 80 test tasks and 20 of 34 dev tasks. It affected the frozen requirement tests and review input. The new code decodes it. The frozen J is not rerun, for budget, so F(V, J) − J is also reported on tasks the frozen splitter handled.

**Gate V.** All three on completed tasks: F(V, J) − J mean at least +0.02; positive on both repositories; share of incorrect candidates with at least one verified violation at least 0.10 above the share of correct ones.

**Budget.** Hard stop at $6. Tasks run in a fixed shuffled order and only complete tasks are evaluated.

**Amendment before any result (2026-11-03).** A one-task pilot (144 calls, $0.10) had 10% unparseable replies, because quoted code breaks JSON escaping. The parser now falls back to field-wise extraction and keeps the raw reply. The pilot rows were deleted and rerun. Measured cost: about $0.0007 per call, 6,499 calls, about $4.7 in total.

## Result (2026-11-03): Gate V failed

Full output: `result.txt`. The $6 cap stopped the run after 57 of 66 tasks (27 openlibrary, 30 qutebrowser), all complete; cost $6.04. The estimate of $4.7 for 66 tasks was too low.

- F(V, J) 0.590 vs J 0.578, +0.012 [-0.025, +0.044]; on the 44 tasks the frozen splitter handled, also +0.012 [-0.031, +0.047]. By repository: openlibrary -0.000, qutebrowser +0.022.
- Verified violations hit both sides: 70% of incorrect and 63% of correct candidates had at least one (gap +0.07, below +0.10).
- Verification did not sharpen the signal: V 0.563 vs unverified 0.576. 1,006 of 2,008 contradiction claims quoted a real diff line, so a real quote is easy to find for a wrong claim.

**Reading.** The skeptical, per-requirement review finds "violations" in most correct patches too. Checking that a quote exists does not check that the claim is right. This is the checker's failure again, in the review.
