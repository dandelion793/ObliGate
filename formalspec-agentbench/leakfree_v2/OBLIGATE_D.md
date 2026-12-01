# ObliGate-D evaluation protocol

ObliGate-D is a **patch ranker**, not a patch acceptance oracle.  It generates
requirement-derived tests before candidate patches are inspected, validates their
execution on the base image, then chooses a small portfolio using only the candidates'
test outcomes.  Official verifier labels are read only after ranking for evaluation.

## What changed

- `gen_repro.py` stores a requirement ledger (`O01`, `O02`, …) and a test-to-obligation
  map in `repro.json`.  The map is traceability metadata, not a claim of one test per
  requirement.
- `analysis/structured_runner.py` is the common candidate runner.  It records `PASS`,
  `ASSERTION_FAIL`, `TEST_ERROR`, `COLLECTION_ERROR`, `SKIP`, `TIMEOUT`, and patch apply
  failures separately.  Only the first two are behavioural outcomes.  Every other
  outcome is an abstention, never a zero test score.
- `analysis/obligate_d.py` builds a portfolio from valid candidate outcomes.  Its utility
  rewards requirement coverage, candidate disagreement, optional mutation kill rate,
  and repeat stability, while penalising redundant pass sets.

## Run on a new candidate pool

Run the normal verifier collector first.  New `verifier_signal.py` records a `nodes`
object and `suite_status` for each candidate.  To inspect a single task manually, put
those candidate records in a JSONL file and run:

```bash
python3 analysis/obligate_d.py \
  EXP/runs/INSTANCE/repro/repro.json CANDIDATES.jsonl \
  --max-tests 8 --out EXP/obligate_d_INSTANCE.json
```

Optional `--mutation-scores` and `--stability-scores` files are JSON maps from test node
ID to a value in `[0, 1]`.  A mutation score is obtained by applying requirement-violating
mutants to the base image and measuring whether the test kills them.  It must be produced
without a gold patch.  Stability is the pass/fail consistency from independent reruns.

`analysis/select_bestk.py` adds `ObliGate-D (discriminative portfolio)` automatically
when every cached candidate record has structured node outcomes.  It intentionally does
not calculate the method on legacy cached records.

## Frozen study design

Before running held-out tasks, freeze the generator prompt, structured runner, portfolio
weights, maximum of eight tests, and candidate source.  Compare on identical patches:

1. regression only;
2. budget-matched ordinary reproduction tests (Agentless-style comparator);
3. requirement tests without portfolio selection;
4. ObliGate-D without mutation scores;
5. complete ObliGate-D.

Report Best-of-4, within-task AUC and MRR only on mixed-candidate tasks, number and type
of abstentions, suite validity, tokens, and wall-clock execution.  Bootstrap by task—not
by individual candidate—and repeat test generation for a prespecified subset of tasks.
