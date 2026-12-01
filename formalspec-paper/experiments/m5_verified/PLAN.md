# ObliGate in the TestGRAD setting (2026-11-04)

**Question.** In the exact candidate setting of TestGRAD (arXiv 2610.10242), SWE-bench Verified with four leaderboard agents, how does the frozen ObliGate compare with TestGRAD's reported Pass@1 of 84.2%?

**Setting.** Candidates: Livesweagent (20251215), Sonar (20251205), OpenHands (20251127), Trae_doubao (20250928), as in TestGRAD's N=4. Patches from the public swe-bench-submissions bucket, resolution from each entry's results.json. Our recomputed bounds: all-four-resolve 0.686 (TestGRAD 0.702), random 0.787 (0.792), oracle 0.870 (0.870). The small gap likely comes from later updates to results.json.

**Only contested tasks matter.** 92 tasks have 1–3 resolved candidates: 26 with 1, 22 with 2, 44 with 3. On the other tasks every selector gets the same outcome.

**Method.** Frozen ObliGate v2, code commit d5235b3 for the port: context selection, probes, checker, review, rank fusion, all Qwen-Plus. Verified has no requirements or interface text, so those inputs are empty, and the method sees only the problem statement. No requirement tests (A4) are generated.

**Metrics.** Pass@1 = (all-four-resolve + expected correct picks on contested) / 500, with ties broken uniformly at random. Share of the random-to-oracle gap captured. Bootstrap CI over contested tasks versus random. Reported for J, E, F(E,J).

**Comparison with TestGRAD.** Its numbers are taken as reported. It used a different LLM (Minimax-m2.7 and others) at much higher cost, and our bounds differ slightly, so the comparison is indicative. The gap share is the fairer number.

**This is a first look, not a confirmatory test.** Nothing is tuned on it.

**Budget.** About $1.5 of LLM cost estimated. Images are pulled per task and removed afterwards if we pulled them.

## Result (2026-11-04)

Full output: `result.txt`. All 92 contested tasks evaluated, none missing. LLM cost about $1.0.

| Selector | Contested accuracy | Pass@1 | Share of random-to-oracle gap |
|---|---:|---:|---:|
| Random | 0.549 | 0.787 | 0.00 |
| Review J | 0.480 | 0.774 | −0.15 |
| Probe evidence E | 0.579 | 0.792 | 0.07 |
| ObliGate F(E,J) | 0.499 | 0.778 | −0.11 |
| TestGRAD (reported) | — | 0.842 | 0.64 |

- J is worse than random: −0.069 [−0.128, −0.012] on contested accuracy. It rated incorrect patches higher on average (83.7) than correct ones (79.3).
- F(E,J) − random: −0.050 [−0.128, +0.029].
- Probes found differing outputs on only about a third of tasks; the checker answered 111 probes.
- By number of correct candidates: with 1 of 4 correct, E 0.446 vs random 0.250; with 3 of 4, every selector is below random.

**Reading.** In TestGRAD's setting, frozen ObliGate does not beat random selection, and TestGRAD's reported 84.2% is far above it. The review signal that carried ObliGate on SWE-bench Pro reverses on these strong agents' Verified patches. Caveats: no requirement text exists on Verified, a different LLM from TestGRAD's, and slightly different bounds.
