# Label audit: are "correct" patches rejected by the checker really correct? (2026-11-02)

**Status.** Post-hoc and exploratory. It uses seen dev and test tasks and changes no frozen result.

**Question.** Hidden tests may be narrow. When the checker rejects a candidate labeled correct, is the rejection a checker error, or did it find a real defect the hidden tests miss? If real defects are common, official labels cap every verifier.

**Sample.** Seed 0. 30 cases of checker rejections on informative probes of candidates labeled correct, 10 per repository. 10 blind controls of rejected candidates labeled incorrect. At most 2 cases per task and 1 per task + candidate. Cases are shuffled, and labels are held in `key.json`, which annotators must not open.

**Categories (one per case).**
- `PATCH_WRONG`: the rejected behavior violates the change request or breaks behavior it should keep.
- `CHECKER_WRONG`: the rejected behavior is acceptable, so the rejection is an error.
- `PROBE_INVALID`: the probe does not validly exercise the change (setup failure, wrong use of the API, environment dependence).
- `UNSURE`: cannot be decided from the material.

**Analysis.** Share of each category among the 30 label-correct cases, with an exact binomial 95% CI, per repository, and agreement (Cohen's kappa) if two annotators label. Controls check that annotators can detect real defects: if few controls are `PATCH_WRONG`, the sheet is not informative enough.

**Reading the result.** A high `PATCH_WRONG` share among label-correct cases points to label noise. It does not prove the checker useful, because the sample covers only rejections, and it does not change the pre-registered verdict.
