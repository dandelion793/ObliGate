"""Stage C of ObliGate v2 (formalspec-paper/experiments/m4_decisive/METHOD_V2.md): offline budget simulation.

All evidence is precomputed by Stages A and B, so this spends nothing. For seeded 1-correct + 3-incorrect subsets, it
simulates which probe's checker verdict to buy next and reports selection accuracy against the number of queries.
Parameters are cross-fitted over task folds.

Usage: python3 m4/stage_c.py <run dir> <task list json> <oracle jsonl> <judge jsonl>
"""
from __future__ import annotations

import json
import math
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from eval import BALANCED, bootstrap  # noqa: E402
from oracle import load_probes  # noqa: E402
from oracle_eval import verdicts, informative  # noqa: E402
from dev_adjudication_eval import a4_score, fuse  # noqa: E402

N_SUBSETS, N_RANDOM, N_FOLDS = 120, 5, 5
BUDGETS = (0, 1, 2, 3, 5, 8, 99)
AUBC = (1, 2, 3, 5)
TAUS = (0.6, 0.7, 0.8, 0.9)
GRID = (0.0, 0.25, 0.5, 1.0, 2.0)


def zscore(d: dict) -> dict:
    vals = [v for v in d.values() if v is not None]
    if len(vals) < 2 or st.pstdev(vals) == 0:
        return {c: 0.0 for c in d}
    m, s = st.mean(vals), st.pstdev(vals)
    return {c: 0.0 if v is None else (v - m) / s for c, v in d.items()}


def load_task(run: Path, t: str, q: dict, judge: dict) -> dict:
    varying, rows, base, _ = load_probes(run / "tasks" / t / "probes")
    pool = [c for c in BALANCED if c in rows]
    labels = {c: rows[c]["label"] for c in pool}
    g = json.loads((run / "tasks" / t / "A4" / "repro.json").read_text())
    orig = {r["cid"]: r for r in map(json.loads, (run / "tasks" / t / "candidates.jsonl").open())}
    a4 = {c: a4_score(orig[c], g) for c in pool if c in orig}
    J = {c: judge.get((t, c), {}).get("p_correct") for c in pool}
    obs = lambda p: {c: rows[c]["obs"][p]["out"] for c in pool if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
    probes = []
    for p in varying:
        out = obs(p)
        b = base[p]["out"]
        if base[p]["tag"] == "PRESERVE" and b.startswith("RET "):
            probes.append({"id": p, "src": "pres", "out": out, "v": {c: o == b for c, o in out.items()}, "blind": {}})
        elif p in q.get(t, {}):
            row = q[t][p]
            ok = set(row["checker_ok"])
            probes.append({"id": p, "src": "chk", "out": out, "v": {c: o in ok for c, o in out.items()},
                           "blind": verdicts(row, {c: rows[c] for c in pool})[0]})
    return {"t": t, "pool": pool, "labels": labels, "zJ": zscore(J), "zA": zscore({c: a4.get(c) for c in pool}),
            "J": J, "a4": a4, "probes": probes}


def reject_rates(tasks: list[dict], src: str, tier: bool = False) -> tuple[float, float]:
    """(r_c, r_w) over informative probes, Laplace-smoothed; tier counts only rejects the blind oracle also makes."""
    n = {0: [1, 2], 1: [1, 2]}
    for d in tasks:
        for p in d["probes"]:
            if p["src"] != src or not informative(p["v"]):
                continue
            for c, ok in p["v"].items():
                n[d["labels"][c]][1] += 1
                n[d["labels"][c]][0] += (not ok) and (not tier or p["blind"].get(c) is False)
    return n[1][0] / n[1][1], n[0][0] / n[0][1]


def fit_prior(tasks: list[dict]) -> tuple[float, float]:
    best, arg = -math.inf, (1.0, 0.0)
    for a in GRID:
        for b in GRID:
            ll = 0.0
            for d in tasks:
                C = [c for c in d["pool"] if d["labels"][c] == 1]
                W = [c for c in d["pool"] if d["labels"][c] == 0]
                for c in C:
                    for w in W:
                        x = a * (d["zJ"][c] - d["zJ"][w]) + b * (d["zA"][c] - d["zA"][w])
                        ll -= math.log1p(math.exp(-x))
            if ll > best:
                best, arg = ll, (a, b)
    return arg


def normalise(lw: dict) -> dict:
    m = max(lw.values())
    w = {c: math.exp(v - m) for c, v in lw.items()}
    s = sum(w.values())
    return {c: v / s for c, v in w.items()}


def apply(lw: dict, p: dict, rates: dict) -> dict:
    rc, rw = rates[p["src"]]
    out = dict(lw)
    for c in lw:
        if c in p["v"]:
            out[c] += math.log(rc / rw) if not p["v"][c] else math.log((1 - rc) / (1 - rw))
    return out


def groups(p: dict, S: list[str]) -> list[list[str]]:
    g: dict = {}
    for c in S:
        if c in p["out"]:
            g.setdefault(p["out"][c], []).append(c)
    return list(g.values())


def voi(lw: dict, p: dict, rates: dict, S: list[str]) -> float:
    gs = groups(p, S)
    if len(gs) < 2:
        return 0.0
    rc, rw = rates["chk"]
    post = normalise(lw)
    cur = max(post.values())
    seen = [c for g in gs for c in g]
    tot = sum(post[c] for c in seen) or 1.0
    ev = 0.0
    for g in gs:
        new = dict(lw)
        for c in seen:
            new[c] += math.log((1 - rc) / (1 - rw)) if c in g else math.log(rc / rw)
        ev += sum(post[c] for c in g) / tot * max(normalise(new).values())
    # outcomes for candidates with no observation keep their mass unchanged
    return ev + (1 - tot) * cur - cur


def accuracy(lw: dict, labels: dict) -> float:
    m = max(lw.values())
    top = [c for c, v in lw.items() if v >= m - 1e-12]
    return sum(labels[c] for c in top) / len(top)


def run_policy(d: dict, S: list[str], lw0: dict, rates: dict, policy: str, rng: random.Random) -> list[dict]:
    """Returns the belief trajectory: state after 0, 1, 2, ... queries."""
    lw = dict(lw0)
    left = [p for p in d["probes"] if p["src"] == "chk" and len(groups(p, S)) >= 2]
    if policy == "random":
        rng.shuffle(left)
    traj = [lw]
    while left:
        if policy == "random":
            p = left.pop()
        elif policy == "split":
            p = max(left, key=lambda x: (min(len(g) for g in groups(x, S)), x["id"]))
            left.remove(p)
        else:
            vals = [(voi(lw, x, rates, S), x["id"], x) for x in left]
            best = max(vals, key=lambda v: (v[0], v[1]))
            if best[0] <= 1e-9:
                break
            p = best[2]
            left.remove(p)
        lw = apply(lw, p, rates)
        traj.append(lw)
    return traj


def at_budget(traj: list[dict], b: int) -> dict:
    return traj[min(b, len(traj) - 1)]


def main():
    run, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    q = {}
    for r in map(json.loads, Path(sys.argv[3]).open()):
        q.setdefault(r["instance_id"], {})[r["probe"]] = r
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    data = [load_task(run, t, q, judge) for t in tasks]
    order = sorted(range(len(data)), key=lambda i: random.Random(f"fold{tasks[i]}").random())
    fold = {order[i]: i % N_FOLDS for i in range(len(order))}
    per = {i: {} for i in range(len(data))}
    conf, risk = [], {tau: [] for tau in TAUS}
    params = []
    for f in range(N_FOLDS):
        train = [data[i] for i in range(len(data)) if fold[i] != f]
        a, b = fit_prior(train)
        rates = {"chk": reject_rates(train, "chk"), "pres": reject_rates(train, "pres"),
                 "tier": reject_rates(train, "chk", tier=True)}
        params.append({"alpha": a, "beta": b, "chk": [round(x, 3) for x in rates["chk"]],
                       "pres": [round(x, 3) for x in rates["pres"]]})
        for i, d in enumerate(data):
            if fold[i] != f:
                continue
            rng = random.Random(f"{d['t']}-C")
            C = [c for c in d["pool"] if d["labels"][c] == 1]
            W = [c for c in d["pool"] if d["labels"][c] == 0]
            subsets = [[rng.choice(C)] + rng.sample(W, 3) for _ in range(N_SUBSETS)]
            acc = {}

            def add(k, x):
                acc.setdefault(k, []).append(x)
            for S in subsets:
                lw0 = {c: a * d["zJ"][c] + b * d["zA"][c] for c in S}
                for p in d["probes"]:  # preservation evidence needs no LLM, so it is in the prior
                    if p["src"] == "pres":
                        lw0 = apply(lw0, p, rates)
                add("prior_J_only", accuracy({c: d["zJ"][c] for c in S}, d["labels"]))
                fus = fuse({c: d["a4"].get(c) for c in S}, {c: d["J"].get(c) for c in S})
                add("F(A4,J)", accuracy(fus, d["labels"]))
                vt = run_policy(d, S, lw0, rates, "voi", rng)
                st_ = run_policy(d, S, lw0, rates, "split", rng)
                rts = [run_policy(d, S, lw0, rates, "random", random.Random(f"{d['t']}{s}{sorted(S)}"))
                       for s in range(N_RANDOM)]
                for bud in BUDGETS:
                    add(f"voi@{bud}", accuracy(at_budget(vt, bud), d["labels"]))
                    add(f"split@{bud}", accuracy(at_budget(st_, bud), d["labels"]))
                    add(f"random@{bud}", st.mean(accuracy(at_budget(t_, bud), d["labels"]) for t_ in rts))
                add("voi_used", len(vt) - 1)
                add("n_diff", sum(p["src"] == "chk" and len(groups(p, S)) >= 2 for p in d["probes"]))
                tier = dict(lw0)
                for p in d["probes"]:
                    if p["src"] != "chk":
                        continue
                    for c in S:
                        if c in p["v"]:
                            rate = rates["tier"] if p["blind"].get(c) is False else None
                            if rate:
                                tier[c] += math.log(rate[0] / rate[1])
                            elif p["v"][c]:
                                tier[c] += math.log((1 - rates["chk"][0]) / (1 - rates["chk"][1]))
                            else:
                                tier[c] += math.log(rates["chk"][0] / rates["chk"][1])
                add("tier_full", accuracy(tier, d["labels"]))
                final = normalise(vt[-1])
                top = max(final, key=final.get)
                conf.append((final[top], accuracy(vt[-1], d["labels"])))
                for tau in TAUS:
                    hit = next((k for k, s in enumerate(vt) if max(normalise(s).values()) >= tau), None)
                    risk[tau].append((hit is not None, accuracy(vt[hit], d["labels"]) if hit is not None else 0.0,
                                      hit or 0))
            per[i] = {k: st.mean(v) for k, v in acc.items()}
    print("fold parameters:", json.dumps(params))
    keys = list(per[0])
    for k in keys:
        xs = [per[i][k] for i in per]
        lo, hi = bootstrap(xs)
        print(f"{k:16s} {st.mean(xs):6.3f}  [{lo:.3f}, {hi:.3f}]")
    aubc = lambda name, i: st.mean(per[i][f"{name}@{b}"] for b in AUBC)
    print("\nAUBC (budgets 1,2,3,5):")
    for n in ("voi", "split", "random"):
        print(f"  {n:8s} {st.mean(aubc(n, i) for i in per):.3f}")
    print("\nGate C:")
    d1 = [aubc("voi", i) - aubc("random", i) for i in per]; lo, hi = bootstrap(d1)
    print(f"  1. VoI - Random AUBC      {st.mean(d1):+.3f} [{lo:+.3f}, {hi:+.3f}]  {'PASS' if lo > 0 else 'FAIL'}")
    d2 = [per[i]["voi@5"] - per[i]["F(A4,J)"] for i in per]; lo2, hi2 = bootstrap(d2)
    print(f"  2. VoI@5 - F(A4,J)        {st.mean(d2):+.3f} [{lo2:+.3f}, {hi2:+.3f}]  {'PASS' if lo2 > 0 else 'FAIL'}")
    d3 = [aubc("voi", i) - aubc("split", i) for i in per]; lo3, hi3 = bootstrap(d3)
    print(f"  (secondary) VoI - Split AUBC {st.mean(d3):+.3f} [{lo3:+.3f}, {hi3:+.3f}]")
    d4 = [per[i]["tier_full"] - per[i]["voi@99"] for i in per]; lo4, hi4 = bootstrap(d4)
    print(f"  (secondary) Tier - VoI full  {st.mean(d4):+.3f} [{lo4:+.3f}, {hi4:+.3f}]")
    print("\nrisk-coverage (VoI, stop at P(top) >= tau):")
    for tau in TAUS:
        rs = risk[tau]; cov = [r for r in rs if r[0]]
        print(f"  tau {tau}: coverage {len(cov) / len(rs):.2f}  accuracy {st.mean(r[1] for r in cov) if cov else 0:.3f}  "
              f"mean queries {st.mean(r[2] for r in cov) if cov else 0:.1f}")
    bins: dict = {}
    for p, y in conf:
        bins.setdefault(min(int(p * 10), 9), []).append((p, y))
    ece = sum(len(v) / len(conf) * abs(st.mean(x[0] for x in v) - st.mean(x[1] for x in v)) for v in bins.values())
    print(f"\nECE of final posterior: {ece:.3f}")
    for b_, v in sorted(bins.items()):
        print(f"  bin {b_ / 10:.1f}: n={len(v)} conf {st.mean(x[0] for x in v):.2f} acc {st.mean(x[1] for x in v):.2f}")


if __name__ == "__main__":
    main()
