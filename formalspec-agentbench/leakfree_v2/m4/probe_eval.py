"""Stage A gate (METHOD_V2.md): can behaviour probes separate correct from incorrect strong-agent patches?

Per task (balanced pool c0-7 / w0-7):
  stable probes   same observation in both base runs (nondeterministic probes dropped)
  varying         stable probes on which the balanced candidates do not all agree
  strict          some probe on which all correct candidates agree on a value v and >= 1 incorrect differs
                  (GATE A: strict-separable tasks >= 40%)
  pair coverage   share of (correct, incorrect) pairs told apart by >= 1 probe
Label-using ceiling (not a method): ideal_oracle scores a candidate by how many strict probes it matches the
correct consensus on -- what a perfect oracle on these probes could reach.
Label-free baseline: consensus (CodeT-style) scores a candidate by the size of its behaviour cluster.

Usage: python3 m4/probe_eval.py <run dir> <task list json>
"""
from __future__ import annotations

import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from eval import BALANCED, HARD, within_auc, best_of_k, bootstrap  # noqa: E402


def signature(row: dict, pid: str) -> str:
    if row["status"] == "OK":
        return row["obs"].get(pid, {}).get("out", "MISSING")
    return row["status"]  # APPLY_FAIL / TIMEOUT / NO_OUTPUT are observations too


def analyse(pd: Path) -> dict | None:
    if not (pd / "cands.jsonl").exists() or not (pd / "base.json").exists():
        return None
    b1, b2 = json.loads((pd / "base.json").read_text())
    rows = {r["cid"]: r for r in map(json.loads, (pd / "cands.jsonl").open())}
    labels = {c: r["label"] for c, r in rows.items()}
    all_ids = sorted({p for r in rows.values() for p in r.get("obs", {})} | set(b1.get("obs", {})))
    if b1["status"] == "OK" and b2["status"] == "OK":
        stable = [p for p in all_ids if p in b1["obs"] and b1["obs"][p]["out"] == b2["obs"].get(p, {}).get("out")]
    else:
        stable = all_ids  # base produced nothing (module-level failure); keep candidate-side probes
    tags = {p: (b1.get("obs", {}).get(p) or next((r["obs"][p] for r in rows.values() if p in r.get("obs", {})), {})
                ).get("tag", "?") for p in stable}
    C, W = [c for c in BALANCED if labels.get(c) == 1], [c for c in BALANCED if labels.get(c) == 0]
    sig = {c: {p: signature(rows[c], p) for p in stable} for c in rows}
    varying = [p for p in stable if len({sig[c][p] for c in C + W}) > 1]
    strict = []
    for p in varying:
        vals = {sig[c][p] for c in C}
        if len(vals) == 1 and any(sig[w][p] not in vals for w in W):
            strict.append(p)
    caught = sum(any(sig[w][p] != sig[C[0]][p] for p in strict) for w in W) / len(W) if W and C else 0.0
    pairs = [(c, w) for c in C for w in W]
    covered = sum(any(sig[c][p] != sig[w][p] for p in varying) for c, w in pairs)
    # ceiling: perfect oracle on strict probes
    cons = {p: sig[C[0]][p] for p in strict}
    ideal = {c: sum(sig[c][p] == cons[p] for p in strict) for c in rows}
    # label-free consensus: cluster size over varying probes
    keys = {c: tuple(sig[c][p] for p in varying) for c in rows}
    size = Counter(keys[c] for c in BALANCED if c in rows)
    consensus = {c: size[keys[c]] for c in rows}
    size_h = Counter(keys[c] for c in HARD if c in rows)
    consensus_h = {c: size_h[keys[c]] for c in rows}
    return {"n_probes": len(all_ids), "n_stable": len(stable), "n_varying": len(varying), "n_strict": len(strict),
            "strict_tags": Counter(tags[p] if tags[p] == "PRESERVE" else "O" for p in strict),
            "strict": bool(strict), "w_caught": caught, "pair_cov": covered / len(pairs) if pairs else 0.0,
            "base_ok": b1["status"] == "OK",
            "apply_fail": sum(r["status"] == "APPLY_FAIL" for r in rows.values()),
            "no_output": sum(r["status"] in ("NO_OUTPUT", "TIMEOUT") for r in rows.values()),
            "auc_ideal": within_auc(ideal, labels, BALANCED), "auc_consensus": within_auc(consensus, labels, BALANCED),
            "b4_ideal": best_of_k(ideal, labels, HARD), "b4_consensus": best_of_k(consensus_h, labels, HARD),
            "b4_random": best_of_k({}, labels, HARD)}


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    res = {t: analyse(run / "tasks" / t / "probes") for t in tasks}
    missing = [t for t, r in res.items() if r is None]
    res = {t: r for t, r in res.items() if r is not None}
    print(f"tasks analysed {len(res)} / {len(tasks)} (missing {len(missing)})")
    for t, r in res.items():
        print(f"  {t.split('__')[1][:40]:40s} probes {r['n_probes']:2d} stable {r['n_stable']:2d} varying "
              f"{r['n_varying']:2d} strict {r['n_strict']:2d} {dict(r['strict_tags'])} w_caught {r['w_caught']:.2f} pair_cov {r['pair_cov']:.2f} "
              f"base_ok {r['base_ok']} applyfail {r['apply_fail']} noout {r['no_output']}")
    n = len(res)
    if not n:
        return
    sep = sum(r["strict"] for r in res.values())
    print(f"\nGATE A  strict-separable tasks: {sep}/{n} = {sep / n:.0%}  (threshold 40%)  -> "
          f"{'PASS' if sep / n >= 0.40 else 'FAIL'}")
    print(f"mean share of incorrect candidates caught by strict probes {st.mean(r['w_caught'] for r in res.values()):.2f}")
    print(f"mean pair coverage {st.mean(r['pair_cov'] for r in res.values()):.2f}; "
          f"tasks with any varying probe {sum(r['n_varying'] > 0 for r in res.values())}/{n}")
    for k in ("auc_ideal", "auc_consensus", "b4_ideal", "b4_consensus", "b4_random"):
        xs = [r[k] for r in res.values()]
        lo, hi = bootstrap(xs)
        print(f"  {k:14s} {st.mean(xs):.3f} [{lo:.3f}, {hi:.3f}]")


if __name__ == "__main__":
    main()
