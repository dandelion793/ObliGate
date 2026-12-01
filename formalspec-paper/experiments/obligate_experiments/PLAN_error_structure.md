# Structural correlation of erroneous evidence — frozen 2026-11-25 before computing (offline)
Data: separating verdicts of both probe sets on Verified dev 92 (Original + S4; line traces available) and Pro dev 80
(M4 + S4-Pro; balanced pool c0-7/w0-7). Error = verdict that rejects >= 1 correct candidate.
Pair relations between two verdicts of the same task (no weights, each relation separately):
- SameRejectedPatch: the rejected sets share >= 1 candidate.
- SameOutputPartition: identical partition of the candidates into output groups.
- SameChangedLines (Verified only): identical set of changed lines reached (union over candidates, from traces).
- SameFailureSignature: identical multiset of result kinds of the rejected candidates (exception type or "RET").
Statistic per relation: among related pairs, P(both wrong) / (P(wrong)^2-type expectation under each null), reported as
observed both-wrong pair count vs null mean, excess ratio and one-sided permutation p (1,000 permutations).
Nulls: (N1) within-task permutation of the error labels across that task's verdicts (fixes errors per task);
(N2) within-task permutation of candidate correctness labels with the number of correct candidates fixed (keeps every
verdict's structure and each candidate's rejection frequency; errors recomputed). N2 is the primary null.
Continue to semantic analysis only if errors concentrate beyond N2 on SameOutputPartition or SameChangedLines
(excess ratio > 1.2 and p < 0.05 on at least one dataset). Association only; no semantic claim.

## Result (2026-11-25; `results/error_structure.{txt,json}`, `m4/error_structure.py`) — frozen rule: NO semantic step; but N2 is flawed
Verified dev (33 tasks, 257 verdicts, 52% erroneous) / Pro (65 tasks, 1189 verdicts, 59% erroneous), observed vs N1:
SameRejectedPatch 1.17 / 1.07; SameOutputPartition 1.10 / 1.10; SameChangedLines 1.27 / n.a.; SameFailureSignature
1.21 / 1.20; all N1 p <= 0.003. Against N2 every ratio is 0.50-0.72 (p ~ 1).
Design flaw found after computing: N2 (permuting candidate correctness) also destroys the checker's real skill — with
random labels the checker's rejections hit "correct" candidates far more often — so the N2 null has many more errors
overall and cannot test clustering at a fixed error rate. Under the rule as frozen (N2 primary) the answer is NO.
Descriptively, at a fixed per-task error count (N1) errors are modestly concentrated (10-27% excess) among verdicts
that reach the same changed lines or share a failure signature / output partition, on both datasets. This is weak
evidence of correlated errors; not enough to motivate a semantic audit under the frozen rule.
Implementation fix before the Pro numbers: labels are the union over both probe sets' OK candidates (KeyError).
