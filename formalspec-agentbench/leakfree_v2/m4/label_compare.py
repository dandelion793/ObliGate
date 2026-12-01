"""Compare model annotations for the label audit and build a blind review queue (plan: experiments/label_audit/PLAN.md).

Usage: python3 m4/label_compare.py <audit dir> <model>
"""
from __future__ import annotations

import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

from math import comb

CATS = ("PATCH_WRONG", "CHECKER_WRONG", "PROBE_INVALID", "UNSURE")


def cp(k: int, n: int) -> str:
    def tail(p: float, a: int, b: int) -> float:
        return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(a, b + 1))

    def solve(f) -> float:  # f is increasing in p
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if f(mid) > 0 else (mid, hi)
        return lo
    lo = 0.0 if k == 0 else solve(lambda p: tail(p, k, n) - 0.025)
    hi = 1.0 if k == n else solve(lambda p: 0.025 - tail(p, 0, k))
    return f"{k}/{n} = {k / n:.0%} [{lo:.0%}, {hi:.0%}]"


def kappa(a: dict, b: dict) -> float:
    ks = sorted(a)
    po = sum(a[k] == b[k] for k in ks) / len(ks)
    ca, cb = Counter(a.values()), Counter(b.values())
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / len(ks) ** 2
    return (po - pe) / (1 - pe)


def main():
    d, model = Path(sys.argv[1]), sys.argv[2]
    c = {r["case"]: r["category"] for r in csv.DictReader((d / "annotations_claude.csv").open())}
    g = {r["case"]: r["category"] for r in map(json.loads, (d / f"model_{model}.jsonl").open())}
    key = json.loads((d / "key.json").read_text())
    agree = [k for k in c if c[k] == g.get(k)]
    print(f"cases {len(c)}; agreement {len(agree)}/{len(c)} = {len(agree) / len(c):.0%}; kappa {kappa(c, g):.2f}")
    print("served by:", {r["model"] for r in map(json.loads, (d / f"model_{model}.jsonl").open())})
    for name, a in (("claude", c), (model, g)):
        for lab, title in ((1, "label correct"), (0, "control, label incorrect")):
            ks = [k for k in a if key[k]["label"] == lab]
            print(f"{name:12s} {title:26s} " + "  ".join(f"{x} {cp(sum(a[k] == x for k in ks), len(ks))}" for x in CATS))
    ks = [k for k in c if key[k]["label"] == 1]
    both = [k for k in ks if c[k] == g[k]]
    print(f"agreed label-correct cases {len(both)}: {dict(Counter(c[k] for k in both))}")
    rng = random.Random(0)
    dis = [k for k in c if c[k] != g[k]]
    sample = rng.sample(sorted(agree), min(10, len(agree)))
    q = sorted(dis + sample)
    with (d / "review_queue.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, ["case", "category", "notes"]); w.writeheader()
        w.writerows({"case": k, "category": "", "notes": ""} for k in q)
    print(f"review queue {len(q)} cases ({len(dis)} disagreements, {len(sample)} random agreements): {q}")


if __name__ == "__main__":
    main()
