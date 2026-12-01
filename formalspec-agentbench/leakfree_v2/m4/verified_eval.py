"""Pass@1 in the TestGRAD N=4 setting (experiments/m5_verified/PLAN.md). No LLM calls.

Usage: python3 m4/verified_eval.py <data dir> <run dir> <oracle jsonl> <judge jsonl>
Tasks where all four candidates resolve count as solved and where none does as unsolved, whatever the selector.
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from oracle import load_probes  # noqa: E402
from v2_eval import evidence, select  # noqa: E402
from verified_setup import AGENTS  # noqa: E402

TESTGRAD = {"P@1": 0.842, "Adv": 0.702, "Exp": 0.792, "Oracle": 0.870}


def main():
    data, run = Path(sys.argv[1]), Path(sys.argv[2])
    orc = by_task(sys.argv[3])
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    res = {a: set(json.loads((data / a / "results.json").read_text())["resolved"]) for a in AGENTS}
    contested = json.loads((data / "contested.json").read_text())
    from datasets import load_dataset
    ids = [r["instance_id"] for r in load_dataset("princeton-nlp/SWE-bench_Verified", split="test").select_columns(["instance_id"])]
    all_ok = sum(all(i in res[a] for a in AGENTS) for i in ids)
    per, missing = {}, []
    for t in contested:
        pd = run / "tasks" / t / "probes"
        if not (pd / "cands.jsonl").exists():
            missing.append(t); continue
        rej, _ = evidence(pd, orc.get(t, {}))
        _, rows, _, _ = load_probes(pd)
        S = sorted(rows)
        lab = {c: rows[c]["label"] for c in S}
        J = {c: judge.get((t, c), {}).get("p_correct") for c in S}
        E = {c: rej.get(c, 0) for c in S}
        per[t] = {"Random": st.mean(lab.values()), "J": select(J, lab, S), "E": select(E, lab, S),
                  "F(E,J)": select(fuse(E, J), lab, S), "k": sum(lab.values())}
    n, N = len(per), len(ids)
    print(f"contested {len(contested)}, evaluated {n}, missing {len(missing)}: {missing}")
    print(f"all four resolve: {all_ok}/{N} = {all_ok / N:.3f}; oracle {(all_ok + len(contested)) / N:.3f}")
    print("selector   contested acc   Pass@1 (missing contested counted at Random)   share of Exp-to-Oracle gap")
    rnd_missing = 0.0  # unknown; reported separately
    exp = (all_ok + sum(per[t]["Random"] for t in per)) / N
    orac = (all_ok + n) / N
    for k in ("Random", "J", "E", "F(E,J)"):
        acc = st.mean(per[t][k] for t in per)
        p1 = (all_ok + sum(per[t][k] for t in per)) / N
        print(f"{k:9s}  {acc:.3f}           {p1:.3f}                                          {(p1 - exp) / (orac - exp):.2f}")
    rng = random.Random(0)
    for k in ("J", "F(E,J)"):
        d = [per[t][k] - per[t]["Random"] for t in per]
        bs = sorted(st.mean(rng.choice(d) for _ in d) for _ in range(10000))
        print(f"  {k} - Random (contested acc): {st.mean(d):+.3f} [{bs[250]:+.3f}, {bs[9750]:+.3f}]")
    for kk in (1, 2, 3):
        ts = [t for t in per if per[t]["k"] == kk]
        if ts:
            print(f"  {kk} of 4 correct (n={len(ts)}): " + ", ".join(f"{k} {st.mean(per[t][k] for t in ts):.3f}" for k in ("Random", "J", "E", "F(E,J)")))
    print(f"\nTestGRAD reported (N=4): P@1 {TESTGRAD['P@1']}, Exp {TESTGRAD['Exp']}, Oracle {TESTGRAD['Oracle']}, "
          f"gap share {(TESTGRAD['P@1'] - TESTGRAD['Exp']) / (TESTGRAD['Oracle'] - TESTGRAD['Exp']):.2f}")


if __name__ == "__main__":
    main()
