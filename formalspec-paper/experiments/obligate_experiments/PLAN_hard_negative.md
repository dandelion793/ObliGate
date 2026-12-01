# Verified hard-negative analysis (attribution only, no algorithm change) — frozen 2026-11-25 before computing
Data: Verified dev 92 and fresh 68 (Original + S4 evidence, J), tasks with k = 2 or 3 correct of 4; Pro comparison on the
same-task 3+1 / 2+2 recompositions (composition experiment design, 60 balanced subsets/task). Offline.

## H1 where the wrong winner's advantage comes from
For each item: P(an incorrect candidate is ranked first) under E_union, J and F(E_union,J), ties in expectation, vs chance
(k=3: 0.25; k=2: 0.5). For items where F selects an incorrect candidate (expected share), mechanism:
E-induced (incorrect in E's top set, J's top is correct), J-induced (J's top incorrect, E's top set all correct or
mixed without it), jointly-induced (both), fusion-induced (neither E's top set nor J's top contains the F winner).
(E's top set counts as "contains" the winner if the winner is in it.)

## H2 surface correctness of incorrect vs correct candidates (label-free features)
Per candidate: patch size; mean added-line Jaccard to the other candidates; crash count (probes where it raises a
crash-type exception while the base returns a value); behavioural consensus (mean agreement with the other candidates
over varying probes); E_union; J. Report means for incorrect vs correct candidates and, within k=3 items, the within-task
AUC of each feature for ranking the lone incorrect candidate as more suspicious (direction fixed per feature: larger
size, lower similarity, more crashes, lower consensus, lower E, lower J = more suspicious), task bootstrap CI.
Public-test pass rate is not available (public tests were never run) and is not reported.
Operational "deceptive patch": an incorrect candidate that is in E_union's top set AND is J's top.

## Continue rule for any hard-negative method (all must hold)
(1) In Verified 2+2/3+1 items, P(incorrect ranked first by F) exceeds chance in BOTH dev and fresh (same direction);
(2) at least one label-free feature has within-task AUC > 0.5 with CI excluding 0.5 on dev AND > 0.5 on fresh;
(3) stable under task bootstrap (the AUC CI criterion). Otherwise stop hard-negative detection; composition and evidence
utility remain the empirical contribution.

## Result (2026-11-25; `results/hard_negative.txt`, `m4/hard_negative.py`) — continue rule NOT fully met (1 fails; 2-3 met)
P(incorrect ranked first by F) - chance: dev k=2 -0.167 [-0.326,-0.008], k=3 +0.087 [-0.040,+0.218]; fresh k=2
+0.137 [-0.059,+0.324], k=3 +0.009 [-0.112,+0.140]; Pro recompositions k=2 -0.160, k=3 -0.095 (both CIs < 0).
(1) fails: no stable above-chance wrong-winner effect on Verified (k=2 signs disagree; k=3 CIs include 0).
Mechanism of F's wrong winners: jointly induced (in E's top set AND J's top) 77-100% on Verified, 73-76% on Pro;
fusion-induced ~0. J's within-task AUC for flagging the lone incorrect patch: Verified 0.49 / 0.45 (J does not
penalise it at all) vs Pro 0.60.
(2)/(3) met: label-free features flagging the lone incorrect patch at k=3 — behavioural consensus AUC dev 0.64
[0.57,0.71], fresh 0.68 [0.59,0.77], Pro 0.69 [0.65,0.73]; code similarity to other candidates dev 0.77 [0.69,0.85],
fresh 0.59 [0.49,0.70], Pro 0.67. Crash count uninformative (0.50); E 0.55/0.62/0.61.
Reading: the wrong winners are not fusion artefacts; they are patches that both the review and the execution evidence
like, and on Verified the review does not discount them. The signals that do flag them are majority-type signals
(behaving/looking unlike the other candidates), which can only work when correct candidates are the majority — the
same composition dependence that made the consensus arm fail on Pro 1+3 (0.234) and help on Verified (0.601 M8).
Per the frozen rule, hard-negative detection is not developed further.
