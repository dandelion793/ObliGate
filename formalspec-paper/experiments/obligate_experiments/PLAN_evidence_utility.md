# Supplementary 2: evidence utility analysis (offline, no model calls) — frozen 2026-11-24 before computing

Question: why can more behavioural differences hurt selection?
Base evidence and added evidence (Verified dev, existing verdicts, J = M7 judge, F(E,J) fixed):
- A: base = Original probe verdicts (92 tasks); added = S4 verdicts.
- B: base = Original + S4 (B0, 20 EFCS tasks); added = EFCS B1 verdicts; separately added = EFCS B2 verdicts.
Unit: one added separating verdict (probe verdict that rejects some candidates and accepts others).
Per unit: correct elimination (rejects >= 1 incorrect and no correct), false elimination (rejects >= 1 correct),
mixed; whether adding it alone to the base changes the task's selected set; and, where available, the label-blind
attribution category (`audits/attribution_blind`, wrong decisions only).
Stepwise injection: units are added to the base in a fixed order (SHA256 of the unit id), the selection accuracy of
F(E,J) is recomputed after each unit; report the curve at 0/25/50/75/100% and the accuracy if only correct-elimination
units (oracle filter, diagnostic upper bound) or only false-elimination units were added.

## Result (2026-11-24; `results/evidence_utility.{txt,json}`, `m4/evidence_utility.py`)
| Setting | base acc | added units (correct / false / mixed) | correct units that change selection alone; mean effect | false units that change selection alone; mean effect | all added | without false units |
|---|---|---|---|---|---|---|
| A: +S4 over Original (92) | 0.593 | 71 / 44 / 33 | 8; +0.061 | 4; -0.053 | 0.612 | 0.625 |
| B: +EFCS B1 over Original+S4 (20) | 0.667 | 13 / 24 / 8 | 0; +0.000 | 6; -0.208 | 0.604 | 0.654 |
| B: +EFCS B2 over Original+S4 (20) | 0.667 | 5 / 8 / 3 | 1; +0.017 | 4; -0.375 | 0.621 | 0.671 |
Stepwise injection (hash order): A rises 0.593 -> 0.614 (75%) -> 0.612; B1 falls 0.667 -> 0.604; B2 flat then 0.621.
Reading: utility is asymmetric and depends on the base state. When the base evidence already selects well, added
correct eliminations are redundant (they mostly hit candidates the base already ranks low), while added false
eliminations can remove the selected correct candidate; the precision needed for added evidence to pay off rises
with base accuracy, and the checker's precision on the new differences (44-50%) is below it.
Agreed label-blind categories of the wrong added verdicts are mostly Specification-Test Conflict.
