"""Stage 2 offline analyses (plan: obligate_experiments/PLAN_stage2_offline.md). No model calls.
Usage: VERIFIED=1 python3 m4/stage2_offline.py [a|b|c ...]
"""
from __future__ import annotations

import itertools
import json
import random
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
from dev_adjudication_eval import fuse  # noqa: E402
from driver import sample_candidates  # noqa: E402
from probes_v3 import TEST_PATH  # noqa: E402
from v2_eval import N_SUBSETS, select  # noqa: E402
from v3_eval import CONTESTED, X, boot, rows_by_task, score, verdicts  # noqa: E402

V = X / "v3_dev"; F3 = X / "v3_frozen"; OB = X / "obligate_experiments"
CRASH = {"TypeError", "AttributeError", "NameError", "UnboundLocalError", "RecursionError", "ImportError",
         "ModuleNotFoundError", "KeyError", "IndexError", "ZeroDivisionError", "AssertionError", "TimeoutError"}


def added_lines(p):
    out, keep = set(), False
    for line in p.splitlines():
        if line.startswith("diff --git"):
            m = re.match(r"diff --git a/(\S+)", line); keep = bool(m) and not TEST_PATH.search(m.group(1))
        elif keep and line.startswith("+") and not line.startswith("+++"):
            s = line[1:].strip()
            if s:
                out.add(s)
    return out


def size(p):
    n, keep = 0, False
    for line in p.splitlines():
        if line.startswith("diff --git"):
            m = re.match(r"diff --git a/(\S+)", line); keep = bool(m) and not TEST_PATH.search(m.group(1))
        elif keep and line[:1] in "+-" and not line.startswith(("+++", "---")):
            n += 1
    return n


def load(key):
    if key == "DV":
        sets = [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")]
        tasks, judge, pro, prun = CONTESTED, X / "m7_genreq_verified/judge.jsonl", False, V / "run_generic"
    elif key == "DF":
        sets = [(F3 / "run_generic", F3 / "pooled68/oracle_generic.jsonl"), (F3 / "run_diff", F3 / "pooled68/oracle_diff.jsonl")]
        tasks, judge, pro, prun = json.load(open(F3 / "fresh_tasks.json")), F3 / "pooled68/judge.jsonl", False, F3 / "run_generic"
    else:
        sets = [(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")]
        tasks, judge, pro, prun = json.load(open(X / "m4_decisive/test_done.json")), X / "m4_decisive/test_judge.jsonl", True, X / "m4_decisive/run"
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    qs = [(r, rows_by_task(o, False)) for r, o in sets]
    D = {}
    for t in tasks:
        E, outs, rows0 = None, {}, None
        for i, (run, q) in enumerate(qs):
            varying, rows, base, ver = verdicts(run / "tasks" / t / "probes", q.get(t, {}), 0)
            rows0 = rows0 or rows
            S = sorted(c for c in rows if not pro or (c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8))
            lab = {c: rows[c]["label"] for c in S}
            e = score(S, rows, varying, ver, lab)[0]
            E = e if E is None else {c: E[c] + e[c] for c in E}
            for p in base:
                outs[(i, p)] = ({c: rows[c]["obs"].get(p, {}).get("out") for c in S if rows[c]["status"] == "OK"},
                                base[p]["out"], p in varying)
        S = sorted(E)
        patches = {c["cid"]: c["patch"] for c in sample_candidates(t, prun) if c["cid"] in S}
        D[t] = {"S": S, "lab": {c: rows0[c]["label"] for c in S}, "E": E,
                "J": {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in S},
                "outs": outs, "patch": patches, "pro": pro}
    return D


def subsets(t, r, n=N_SUBSETS):
    if not r["pro"]:
        return [r["S"]]
    C = sorted(c for c in r["S"] if r["lab"][c]); W = sorted(c for c in r["S"] if not r["lab"][c])
    if not C or not W:
        return []
    rng = random.Random(f"{t}-v2")
    return [sorted([rng.choice(C)] + rng.sample(W, min(3, len(W)))) for _ in range(N_SUBSETS)][:n]


def feats(r, S):
    sz = st.mean(size(r["patch"].get(c, "")) for c in S)
    al = {c: added_lines(r["patch"].get(c, "")) for c in S}
    jac = st.mean((len(al[a] & al[b]) / len(al[a] | al[b])) if (al[a] | al[b]) else 1.0 for a, b in itertools.combinations(S, 2))
    sig = {c: tuple(o.get(c) for (o, _, _) in r["outs"].values()) for c in S}
    div = len(set(sig.values())) / len(S)
    vary = [k for k, (o, _, _) in r["outs"].items() if len({o.get(c) for c in S}) > 1]
    vshare = len(vary) / max(len(r["outs"]), 1)
    inc = [c for c in S if not r["lab"][c]]
    obs = 0
    for c in inc:
        for (o, b, _) in r["outs"].values():
            x = o.get(c) or ""
            m = re.match(r"EXC ([A-Za-z_][\w.]*)", x)
            if m and m.group(1).split(".")[-1] in CRASH and any((o.get(d) or "").startswith("RET") for d in S if d != c):
                obs += 1; break
    lab = {c: r["lab"][c] for c in S}
    acc = select(fuse({c: r["E"][c] for c in S}, {c: r["J"][c] for c in S}), lab, S)
    return {"size": sz, "sim": jac, "div": div, "vshare": vshare, "correct_share": st.mean(lab.values()),
            "fail_obs": obs / max(len(inc), 1), "gain": acc - st.mean(lab.values())}


def part_a(DS):
    print("\n#### (a) candidate-pool characterization")
    items = {}
    for k, D in DS.items():
        items[k] = [(t, feats(r, S)) for t, r in D.items() for S in subsets(t, r, 20 if r["pro"] else 1)]
    keys = ["size", "sim", "div", "vshare", "correct_share", "fail_obs", "gain"]
    for k, its in items.items():
        print(f"  {k}: items {len(its)}  " + "  ".join(f"{x} median {st.median(i[1][x] for i in its):.3f}" for x in keys))
    alld = sorted(i[1]["div"] for its in items.values() for i in its)
    cut = [alld[len(alld) // 3], alld[2 * len(alld) // 3]]
    print(f"  behavioural-diversity tertile cut points {cut[0]:.3f}, {cut[1]:.3f}")
    for k, its in items.items():
        row = []
        for lo, hi, name in ((-1, cut[0], "low"), (cut[0], cut[1], "mid"), (cut[1], 9, "high")):
            g = [i[1]["gain"] for i in its if lo <= i[1]["div"] < hi] if name != "low" else [i[1]["gain"] for i in its if i[1]["div"] < hi]
            row.append(f"{name} n={len(g)} gain {st.mean(g):+.3f}" if g else f"{name} n=0")
        print(f"  {k} gain by diversity: " + " | ".join(row))
    # matched: each Verified item -> nearest Pro item on standardized size, sim, div, vshare
    P = items["DP"]; f4 = ["size", "sim", "div", "vshare"]
    allv = [i[1] for its in items.values() for i in its]
    mu = {x: st.mean(a[x] for a in allv) for x in f4}; sd = {x: st.pstdev(a[x] for a in allv) or 1 for x in f4}
    z = lambda a: [(a[x] - mu[x]) / sd[x] for x in f4]
    PZ = [(z(p[1]), p[1]["gain"]) for p in P]
    for k in ("DV", "DF"):
        d = []
        for t, a in items[k]:
            za = z(a)
            best = min(PZ, key=lambda q: sum((u - v) ** 2 for u, v in zip(za, q[0])))
            d.append((a["gain"], best[1]))
        m, lo, hi = boot([g - pg for g, pg in d])
        print(f"  matched {k} vs nearest Pro items: {k} gain {st.mean(g for g, _ in d):+.3f}, matched-Pro gain "
              f"{st.mean(pg for _, pg in d):+.3f}; difference {m:+.3f} [{lo:+.3f}, {hi:+.3f}]; unmatched Pro gain {st.mean(p[1]['gain'] for p in P):+.3f}")
    json.dump({k: [i[1] for i in its] for k, its in items.items()}, open(OB / "results/stage2_pool_features.json", "w"))


PB = {}


def part_b():
    print("\n#### (b) decision-critical evidence")
    from evidence_utility import base_E, units, sel_set
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(X / "m7_genreq_verified/judge.jsonl"))}
    et = json.load(open(OB / "efcs/tasks.json"))
    settings = [("A +S4 over Original (Verified 92)", CONTESTED, [(V / "run_generic", V / "oracle_generic.jsonl")], [("S4", V / "run_diff", V / "oracle_diff.jsonl")]),
                ("B +EFCS B1 over Original+S4 (20)", et, [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")], [("EFCS_B1", OB / "efcs/run_B1", OB / "efcs/oracle_B1.jsonl")]),
                ("B +EFCS B2 over Original+S4 (20)", et, [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")], [("EFCS_B2", OB / "efcs/run_B2", OB / "efcs/oracle_B2.jsonl")])]
    for title, tasks, bsets, asets in settings:
        bq = [(r, rows_by_task(o, False)) for r, o in bsets]
        base_units = {}
        B, J, L, U = {}, {}, {}, []
        for t in tasks:
            E, rows = base_E(bq, t); S = sorted(E)
            B[t] = E; L[t] = {c: rows[c]["label"] for c in S}; J[t] = {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in S}
            base_units[t] = [u for i, (r, q) in enumerate(bq) for u in units(f"base{i}", r, q, t)]
            for name, run, oj in asets:
                U += units(name, run, rows_by_task(oj, False), t)
        for u in U:
            lab = L[u["task"]]; rc = sum(lab.get(c, 0) for c in u["rej"]); rw = len(u["rej"]) - rc
            u["type"] = "correct" if rw and not rc else ("false" if rc and not rw else "mixed")
            E2 = {c: B[u["task"]][c] - (c in u["rej"]) for c in B[u["task"]]}
            u["critical"] = sel_set(E2, J[u["task"]]) != sel_set(B[u["task"]], J[u["task"]])
            S = sorted(lab)
            u["delta"] = select(fuse(E2, J[u["task"]]), lab, S) - select(fuse(B[u["task"]], J[u["task"]]), lab, S)
            lead = sel_set(B[u["task"]], J[u["task"]])
            u["leader_correct"] = st.mean(lab[c] for c in lead)
            others = [w for w in U if w["task"] == u["task"] and w is not u] + base_units[u["task"]]
            u["corrob"] = any(w["id"].split("|")[2] != u["id"].split("|")[2] and (w["rej"] & u["rej"]) for w in others)
            u["corrob_other_src"] = any(w["id"].split("|")[0] != u["id"].split("|")[0] and w["id"].split("|")[2] != u["id"].split("|")[2]
                                        and (w["rej"] & u["rej"]) for w in others)
        print(f"  {title}: units {len(U)}")
        rec = PB.setdefault(title, {})
        for ty in ("correct", "false", "mixed"):
            us = [u for u in U if u["type"] == ty]
            if us:
                cr = [u for u in us if u["critical"]]
                rec[ty] = {"n": len(us), "critical": len(cr), "leader_correct": (st.mean(u['leader_correct'] for u in cr) if cr else None),
                           "effect": (st.mean(u['delta'] for u in cr) if cr else None), "corrob": sum(u['corrob'] for u in cr)}
                print(f"    {ty:7s} n={len(us):3d} decision-critical {len(cr):3d} ({len(cr) / len(us):.0%}); among critical: base leader "
                      f"correct {(st.mean(u['leader_correct'] for u in cr) if cr else float('nan')):.2f}, mean effect {st.mean(u['delta'] for u in cr) if cr else 0:+.3f}; "
                      f"corroborated {sum(u['corrob'] for u in cr)}, other-source {sum(u['corrob_other_src'] for u in cr)}")
        def acc(keep):
            E = {t: dict(B[t]) for t in tasks}
            for u in U:
                if keep(u):
                    for c in u["rej"]:
                        E[u["task"]][c] -= 1
            return st.mean(select(fuse(E[t], J[t]), L[t], sorted(L[t])) for t in tasks)
        rec["policies"] = {"M0": acc(lambda u: True), "M1": acc(lambda u: False), "M2": acc(lambda u: (not u['critical']) or u['corrob']),
                           "M3": acc(lambda u: (not u['critical']) or u['corrob_other_src']), "Oracle": acc(lambda u: u['delta'] >= 0)}
        print(f"    policies: M0 all {acc(lambda u: True):.3f} | M1 none {acc(lambda u: False):.3f} | "
              f"M2 critical needs corroboration {acc(lambda u: (not u['critical']) or u['corrob']):.3f} | "
              f"M3 critical needs other-source corroboration {acc(lambda u: (not u['critical']) or u['corrob_other_src']):.3f} | "
              f"Oracle {acc(lambda u: u['delta'] >= 0):.3f}")


def part_c(DS):
    print("\n#### (c) counterfactual error injection (accuracy change vs injected precision p)")
    ps = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    for k, D in DS.items():
        its = [(t, r, S) for t, r in D.items() for S in subsets(t, r, 10 if r["pro"] else 1)]
        nsim = 30 if D[next(iter(D))]["pro"] else 200
        for target in ("random", "leader"):
            for kk in (1, 2, 4):
                rng = random.Random(f"{k}-{target}-{kk}")
                line = []
                for p in ps:
                    deltas = []
                    for t, r, S in its:
                        lab = {c: r["lab"][c] for c in S}; J = {c: r["J"][c] for c in S}; E0 = {c: r["E"][c] for c in S}
                        a0 = select(fuse(E0, J), lab, S)
                        C = [c for c in S if lab[c]]; W = [c for c in S if not lab[c]]
                        if not C or not W:
                            continue
                        tot = 0.0
                        for _ in range(nsim):
                            E = dict(E0)
                            for _ in range(kk):
                                pool = W if rng.random() < p else C
                                F = fuse(E, J); top = max(F, key=F.get)
                                c = top if target == "leader" and top in pool else rng.choice(pool)
                                E[c] -= 1
                            tot += select(fuse(E, J), lab, S)
                        deltas.append(tot / nsim - a0)
                    line.append(st.mean(deltas))
                be = next((f"{ps[i - 1] + (ps[i] - ps[i - 1]) * (-line[i - 1]) / (line[i] - line[i - 1]):.2f}"
                           for i in range(1, len(ps)) if line[i - 1] < 0 <= line[i]), ">0.9" if line[-1] < 0 else "<0.3")
                print(f"  {k} {target:6s} k={kk}: " + " ".join(f"p{p:.1f} {d:+.3f}" for p, d in zip(ps, line)) + f"  break-even p {be}")
    print("  (Pro: 10 subsets/task x 30 simulations; Verified: 200 simulations; computational reduction from plan)")


def main():
    parts = sys.argv[1:] or ["a", "b", "c"]
    DS = {k: load(k) for k in ("DV", "DF", "DP")} if ("a" in parts or "c" in parts) else {}
    if "a" in parts:
        part_a(DS)
    if "b" in parts:
        part_b()
        (OB / "results/stage2_b.json").write_text(json.dumps(PB, indent=1))
    if "c" in parts:
        part_c(DS)


if __name__ == "__main__":
    main()
