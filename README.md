# Artifact: When Does Behavioral Evidence Help? (anonymized for review)

Layout (scripts use absolute paths rooted at `/ARTIFACT`):
- `formalspec-paper/experiments/` - all stored runs: probes, executions, checker verdicts, reviews, TestGRAD
  reimplementation outputs, pre-registered plans (`obligate_experiments/PLAN_*.md`, `v3_frozen/PLAN.md`,
  `v3_deepswe/PLAN.md`), analysis results (`obligate_experiments/results/`), run logs.
- `formalspec-paper/experiments/obligate_experiments/ARTIFACT_INDEX.md` - paper section -> plan -> script -> result.
- `formalspec-paper/paper/` - LaTeX sources; `make_numbers.py` generates every number, table and plot
  (`generated/numbers.tex`, `generated/provenance.json` maps each macro to its result file).
- `datasets/testgrad_setting/` (Verified collections: contested tasks, agent provenance) and `datasets/deepswe_fresh/`
  (DeepSWE candidate pools built from SWEPatchTest; `candidates_all.json.gz` must be gunzipped before re-running `m4/deepswe_setup.py`).
- `formalspec-agentbench/leakfree_v2/` - ObliGate pipeline (`m4/`), TestGRAD reimplementation (`m4/testgrad.py`),
  evaluation (`m4/v2_eval.py`, `m4/v3_eval.py`) and all analysis scripts (`m4/*.py`).

## Reproducing the paper's numbers (no LLM calls, no Docker)
    sudo ln -s "$PWD" /ARTIFACT            # or edit the root paths
    pip install numpy
    cd /ARTIFACT/formalspec-paper/paper && python3 make_numbers.py && latexmk -pdf main.tex
    cd /ARTIFACT/formalspec-agentbench/leakfree_v2
    VERIFIED=1 python3 m4/final_audit.py       # provenance of all macros, native vs converted TestGRAD scores, H1-H4
    VERIFIED=1 python3 m4/v58_offline.py       # O1-O4 (checker/review split, chance-adjusted utility, exact break-even)
    VERIFIED=1 python3 m4/v58b_offline.py      # O5-O7 (state-dependent utility, joint distribution, exact two-step)
Other analyses: see the Script column of `ARTIFACT_INDEX.md` (each script's docstring gives its command).

## Re-running the pipeline (LLM calls, Docker)
`m4/driver.py` runs ObliGate on a task list; `m4/testgrad.py` runs the TestGRAD reimplementation. Both need an
OpenAI-compatible endpoint (key in the `QWEN_API_KEY` environment variable or an env file; see `run_pipeline.py`) and the benchmark images
(SWE-bench Pro V2 / SWE-bench Verified / DeepSWE via SWEPatchTest). Patches are applied with the container's own git.

## Omitted
- Public third-party data needed only to re-run the pipeline: the raw SWEPatchTest release (`datasets/swepatchtest/`)
  and the SWE-bench Pro repository (`SWE-bench_Pro-os/`); obtain them from their public sources.
- Copies of the public SWE-bench Pro dataset used by an early harness check (`m1_harness_check/*.csv`).
- Agent trajectories of a pilot baseline (`harbor_jobs/`), not used in the paper.
- `experiments/label_audit/key.json` (blinding key of a label audit not used in the paper).
- Internal review notes and editor configuration. User names and home paths are replaced by `/ARTIFACT` and `anon`.
