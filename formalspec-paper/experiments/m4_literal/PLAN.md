# Literal requirement coverage L (exploration, 2026-11-03)

**Status.** Exploratory, on the 80 test tasks already used by the pre-registered M4 v2 run. It changes nothing in that result and cannot confirm anything. It only decides whether a fresh pre-registration on unused tasks is worth doing.

**Rule, fixed in `m4/literal_eval.py`, commit 4590422, sha256 prefix 1ddd61b6f7f2cac3, before any test result.** No LLM, no Docker, no labels.
- Tokens from the requirement text: backticked or quoted strings, snake_case and CamelCase identifiers, dotted names.
- Direction per sentence. "Replace A with B": A must go, the rest must appear. A sentence with a removal verb: its tokens must go. Otherwise they must appear. A token claimed both ways is dropped.
- An add token is met if it is in a candidate's added source lines. A remove token is met if it is in deleted lines and not in added lines. Test files and documents are ignored.
- Only tokens met by some but not all of the pool count. L is the share met.

**Known from dev (`dev_result.txt`).** The direction rule lowered dev slightly: L 0.615 vs 0.627 without it, F(L,F(E,J)) 0.729 vs 0.745. It is kept because it was chosen on meaning, not on score.

**Go rule, fixed before the test run.** Plan the unused-task confirmation only if F(L,J) − J mean is at least +0.02 on the 80 tasks and positive on at least 2 of 3 repositories. The size control and other differences are reported without a rule.

**One run.** No rule change after seeing the test result.

## Result (2026-11-03): NO GO

Full output: `test_result.txt`. Run once on 80 tasks, with no rule change. The frozen baselines reproduce: F(E,J) 0.608, F(A4,J) 0.611, J 0.597.

- F(L,J) 0.575 vs J 0.597, difference -0.022 [-0.052, +0.008].
- F(L,F(E,J)) 0.597 vs F(E,J) 0.608, difference -0.011 [-0.042, +0.021]; on dev it was 0.729.
- L alone 0.537, below J by -0.060 [-0.113, -0.007]. L does beat patch size, 0.470, by +0.066 [+0.025, +0.109].
- By repository, L: ansible 0.621, openlibrary 0.523, qutebrowser 0.514. The gain is positive only on ansible (+0.042 [-0.032, +0.133]).

**Reading.** L carries a real but weak signal that is strong only on ansible, the same pattern as probe evidence. The unused-task confirmation is not justified. This remains post hoc on a used test set.
