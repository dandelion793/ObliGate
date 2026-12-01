# Independent check of the Pro-type result on fresh DeepSWE tasks — frozen 2026-11-24 before any output

## Why
The only positive ObliGate result (Pro dev: F(E,J) 0.376 single probe set, 0.392 with Original+S4) was never
confirmed on unseen tasks. DeepSWE Python tasks in SWEPatchTest share the candidate-pool source with Pro (multi-agent
pools labelled by the benchmark verifiers) and were never used in ObliGate development.

## Data
All 33 DeepSWE Python tasks in SWEPatchTest (`swepatchtest_v2.jsonl`, swe_type deepswe, language python). Task text =
the DeepSWE instruction (identical to SWEPatchTest problem_statement); requirements/interface empty. Images: the
public ECR images named in each task's task.toml (datacurve-ai/deep-swe). Candidates: seed-0 sample of 8 correct +
14 incorrect (driver.sample_candidates), balanced pool c0-7/w0-7, 120 seeded 1-correct+3-incorrect subsets per task
(as Pro M4). Tasks with no correct or no incorrect candidate in the balanced pool are excluded by construction.
Used: none of these tasks was seen in development.

## Frozen method (unchanged code paths)
Context selection (gen_repro, as Verified setup); two probe sets with probes_v3 (generic = v2 prompt, diff = S4 prompt,
S4_CAP=2500 as on Pro); v2 checker (oracle.py --checker-only) on each; review J (llm_judge.py); E_union = sum of both
sets' E; selection F(E_union, J). Qwen-Plus throughout.

## Hypotheses (paired task bootstrap, 10,000 resamples, seed 0; unit = task, value = mean over its 120 subsets)
- H1 (primary): F(E_union,J) - Random (0.25).
- H2: F(E_union,J) - J.
- H3: F(E_generic,J) (the M4 single-set method) - Random.
Each: CONFIRMED if the 95% CI excludes 0 in favour; CONSISTENT if mean > 0; NOT CONFIRMED otherwise.
Also reported: E alone, pool features (stage 2 definitions), cost per task. TestGRAD is not run (budget).

## Budget and load
~ $3.3 (context, two probe sets, two checker runs, review); hard stop $4.5. One probe lane with 2 containers (host
shared with another project's evaluation), images pulled per task and removed afterwards.

## Result (2026-11-25, frozen evaluation `m4/deepswe_eval.py`, run once; full output in result.txt)
33/33 tasks evaluated; tasks with probe evidence: generic 25, union 32.
Random 0.250 | J 0.289 | E_generic 0.279 | F(E_generic,J) 0.295 | E_union 0.341 | F(E_union,J) 0.303
- H1 F(E_union,J) - Random: +0.053 [-0.018, +0.127] -> CONSISTENT (not CONFIRMED)
- H2 F(E_union,J) - J: +0.014 [-0.051, +0.076] -> CONSISTENT
- H3 F(E_generic,J) - Random: +0.045 [-0.013, +0.106] -> CONSISTENT
- Reported (not a hypothesis): E_union - Random +0.091 [+0.009, +0.178].
Recorded spend: checkers $0.069 + $0.103, review $0.913; setup/probe spend not logged per step (each step under its LLM_CAP_USD).
