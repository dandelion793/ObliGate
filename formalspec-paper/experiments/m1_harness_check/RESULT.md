# M1: official harness sanity check (2026-10-17)

Harness: scaleapi/SWE-bench_Pro-os @ 66f9276, `swe_bench_pro_eval.py --use_local_docker`, images `jefzda/sweap-images`.
Instances: `ids.txt` (2 ansible, 2 openlibrary, 1 qutebrowser).

| Dataset | Gold patch | Empty patch | Verdict |
|---|---|---|---|
| SWE-bench Pro **v1** (`load_dataset(..., "v1")`, 731 tasks) | 5/5 resolved | 0/5 resolved | PASS |
| HF default (= **V2**) metadata + v1 images | 1/5 | 1/5 | INVALID: V2 expects `/tests/test_patch.patch`, which v1 images lack (`v2_mixed_attempt/`) |

Note: HF `default` became V2 on 2026-09-22. Always pass the config name explicitly.

## V2 (Harbor 0.24.0, `-e docker`, same 5 instances)

| Agent | Reward 1.0 | Reward 0.0 | Verdict |
|---|---|---|---|
| `-a oracle` (reference patch) | 5/5 | 0 | PASS (runtime 6m48s) |
| `-a nop` (empty patch) | 0 | 5/5 | PASS (runtime 1m48s) |

Results: `harbor_jobs/v2-oracle/result.json`, `harbor_jobs/v2-nop/result.json`. The local Docker environment is a valid substitute for Modal.
Harbor venv: `/ARTIFACT/.tools/harbor-venv`.
