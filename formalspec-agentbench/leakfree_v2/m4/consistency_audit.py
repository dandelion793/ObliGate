"""Consistency audit (zero LLM cost): comparability of the Pro, DeepSWE and Verified-fresh candidate collections, and
a unified end-to-end cost table. Reads existing artefacts only.
Usage: python3 m4/consistency_audit.py  -> results/consistency_audit.{txt,json}
"""
from __future__ import annotations

import ast
import glob
import json
import os
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
X = Path("/ARTIFACT/formalspec-paper/experiments")
R = X / "obligate_experiments/results"
SPT = Path("/ARTIFACT/datasets/swepatchtest/swepatchtest_v2.jsonl")
PRICE_IN, PRICE_OUT = 0.40e-6, 1.20e-6

COLL = {
    "Pro": dict(tasks=json.load(open(X / "m4_decisive/test_done.json")), cand=X / "m4_decisive/run/candidates",
                probes={"generic": X / "m4_decisive/run", "diff": X / "v3_dev/run_diff_pro"}),
    "DeepSWE": dict(tasks=json.load(open(X / "v3_deepswe/run_generic/tasks.json")), cand=X / "v3_deepswe/run_generic/candidates",
                    probes={"generic": X / "v3_deepswe/run_generic", "diff": X / "v3_deepswe/run_diff"}),
    "Verified-fresh": dict(tasks=json.load(open(X / "v3_frozen/fresh_tasks.json")), cand=X / "v3_frozen/pooled68/run_generic/candidates",
                           probes={"generic": X / "v3_frozen/pooled68/run_generic", "diff": X / "v3_frozen/pooled68/run_diff"}),
}
DEDUP = lambda xs: list(dict.fromkeys(x for x in xs if x.strip()))


def q(xs):
    xs = sorted(xs)
    if not xs:
        return "-"
    return f"median {st.median(xs):g} [min {xs[0]:g}, max {xs[-1]:g}]"


def patch_stats(p: str):
    files = len(re.findall(r"^diff --git ", p, re.M))
    add = sum(1 for l in p.splitlines() if l.startswith("+") and not l.startswith("+++"))
    rem = sum(1 for l in p.splitlines() if l.startswith("-") and not l.startswith("---"))
    return files, add + rem


def toks(s: str) -> set:
    return set(re.findall(r"[a-z_][a-z0-9_]{2,}", s.lower()))


def scan_spt(want: set) -> dict:
    out = {}
    with SPT.open() as fh:
        for line in fh:
            if not any(t in line[:400] for t in want):
                continue
            r = json.loads(line)
            if r["instance_id"] in want:
                out[r["instance_id"]] = {k: r[k] for k in ("repo", "swe_type", "language", "problem_statement")} | {
                    "n_correct_raw": len(r["correct_patches"]), "n_incorrect_raw": len(r["incorrect_patches"]),
                    "correct": DEDUP(r["correct_patches"]), "incorrect": DEDUP(r["incorrect_patches"])}
    return out


def main():
    rep, js = [], {}
    P = lambda *a: rep.append(" ".join(str(x) for x in a))
    spt = scan_spt(set(COLL["Pro"]["tasks"]) | set(COLL["DeepSWE"]["tasks"]))
    import v1_task
    dsr = json.load(open("/ARTIFACT/datasets/deepswe_fresh/rows.json"))

    P("# Part A: comparability of the candidate collections\n")
    texts = {}
    for name, c in COLL.items():
        T = c["tasks"]; d = js.setdefault(name, {})
        pools = {t: json.load(open(c["cand"] / f"{t}.json")) for t in T}
        nC = [len(pools[t]["correct"]) for t in T]; nW = [len(pools[t]["incorrect"]) for t in T]
        bal = [(min(8, a), min(8, b)) for a, b in zip(nC, nW)]
        usable = sum(a > 0 and b >= 3 for a, b in bal)
        if name == "Verified-fresh":
            import verified_task
            repos = [verified_task.load_task(t)["repo"] for t in T]
            texts[name] = {t: verified_task.load_task(t)["problem_statement"] for t in T}
            req = [bool(verified_task.load_task(t).get("requirements")) for t in T]
            src = "SWE-bench Verified agent submissions (VERIFIED_AGENTS), one 4-candidate pool per task, natural k"
        else:
            repos = [spt[t]["repo"] for t in T]
            texts[name] = {t: spt[t]["problem_statement"] for t in T}
            same = sum(pools[t]["correct"] == spt[t]["correct"] and pools[t]["incorrect"] == spt[t]["incorrect"] for t in T)
            d["pool_equals_spt_dedup"] = f"{same}/{len(T)}"
            types = Counter((spt[t]["swe_type"], spt[t]["language"]) for t in T)
            src = f"SWEPatchTest v2 correct_patches/incorrect_patches, dedup; types {dict(types)}"
            if name == "Pro":
                req = [bool(v1_task.load_task(t).get("requirements")) for t in T]
            else:
                req = [False for _ in T]
        conflict = sum(len(set(pools[t]["correct"]) & set(pools[t]["incorrect"])) > 0 for t in T)
        rc = Counter(repos)
        fsC, fsW = [], []
        for t in T:
            for p in pools[t]["correct"]:
                fsC.append(patch_stats(p))
            for p in pools[t]["incorrect"]:
                fsW.append(patch_stats(p))
        d.update(tasks=len(T), repos=len(rc), max_tasks_per_repo=max(rc.values()), source=src,
                 usable_1plus3=usable, label_conflict_tasks=conflict, requirements_nonempty=sum(req))
        P(f"## {name}: {len(T)} tasks, {len(rc)} repos (max {max(rc.values())} tasks/repo)")
        P(f"source: {src}")
        if "pool_equals_spt_dedup" in d:
            P(f"pool file == SWEPatchTest dedup lists: {d['pool_equals_spt_dedup']}")
        P(f"pool correct {q(nC)}; incorrect {q(nW)}")
        P(f"balanced pool (c0-7/w0-7) correct {q([a for a, _ in bal])}; incorrect {q([b for _, b in bal])}")
        P(f"tasks usable for 1-correct+3-incorrect subsets: {usable}/{len(T)}")
        P(f"patch files changed: correct {q([f for f, _ in fsC])}; incorrect {q([f for f, _ in fsW])}")
        P(f"patch lines changed: correct {q([l for _, l in fsC])}; incorrect {q([l for _, l in fsW])}")
        P(f"tasks with an identical patch labelled both correct and incorrect: {conflict}")
        P(f"tasks with a non-empty requirements field: {sum(req)}/{len(T)}")
        P(f"top repos: {rc.most_common(5)}\n")
        d["repo_counts"] = dict(rc)

    P("## Duplicates")
    allt = [(n, t, toks(s)) for n in texts for t, s in texts[n].items()]
    near = []
    for i in range(len(allt)):
        for j in range(i + 1, len(allt)):
            a, b = allt[i][2], allt[j][2]
            if a and b and len(a & b) / len(a | b) >= 0.6:
                near.append((allt[i][0], allt[i][1], allt[j][0], allt[j][1], round(len(a & b) / len(a | b), 2)))
    P(f"problem-statement pairs with token Jaccard >= 0.6 (within or across collections): {len(near)}")
    for x in near[:10]:
        P("  ", x)
    ro = {n: set(js[n]["repo_counts"]) for n in COLL}
    P(f"repo overlap Pro-DeepSWE: {sorted(ro['Pro'] & ro['DeepSWE'])}; Pro-Verified: {sorted(ro['Pro'] & ro['Verified-fresh'])}; "
      f"DeepSWE-Verified: {sorted(ro['DeepSWE'] & ro['Verified-fresh'])}")
    js["near_duplicates"] = near
    js["repo_overlap"] = {k: sorted(v) for k, v in {"Pro-DeepSWE": ro["Pro"] & ro["DeepSWE"], "Pro-Verified": ro["Pro"] & ro["Verified-fresh"],
                                                     "DeepSWE-Verified": ro["DeepSWE"] & ro["Verified-fresh"]}.items()}

    P("\n## Method configuration actually recorded in the probe runs")
    for name, c in COLL.items():
        for v, run in c["probes"].items():
            nobs, att, ptok, ctok, nc, have = [], [], [], [], [], 0
            for t in c["tasks"]:
                g = run / "tasks" / t / "probes" / "gen.json"
                if not g.exists():
                    continue
                have += 1
                r = json.loads(g.read_text())
                a = r["attempts"] if isinstance(r["attempts"], list) else ast.literal_eval(r["attempts"])
                tk = r["tokens"] if isinstance(r["tokens"], dict) else ast.literal_eval(r["tokens"])
                att.append(len(a)); nobs.append(a[-1].get("n_obs", 0))
                ptok.append(tk.get("prompt_tokens", 0)); ctok.append(tk.get("completion_tokens", 0))
                cj = run / "tasks" / t / "probes" / "cands.jsonl"
                if cj.exists():
                    nc.append(sum(1 for _ in open(cj)))
            js[name].setdefault("probes", {})[v] = dict(tasks=have, n_obs=nobs, attempts=att, prompt=ptok, completion=ctok, cands=nc)
            P(f"{name:15s} {v:8s} tasks {have}/{len(c['tasks'])}; probes/set {q(nobs)}; attempts {q(att)}; "
              f"candidates executed {q(nc)}; gen tokens prompt {q(ptok)}, completion {q(ctok)}")

    P("\n# Part B: unified end-to-end cost (Verified fresh 68; TestGRAD on 52)\n")
    V = X / "v3_frozen"

    def spend(f):
        m = re.findall(r"spend:? (\{.*\})", open(f).read())
        return ast.literal_eval(m[-1]) if m else None
    stages = {"requirement ledger": ["genreq.log", "genreq38.log"],
              "checker (2 sets)": ["oracle_generic.log", "oracle_diff.log", "oracle38_generic.log", "oracle38_diff.log"],
              "review J": ["judge.log", "judge38.log"]}
    cost = {}
    for s, fs in stages.items():
        p = c_ = 0
        for f in fs:
            d = spend(V / f); p += d["prompt"]; c_ += d["completion"]
        cost[s] = (p, c_)
    vp = js["Verified-fresh"]["probes"]
    cost["probe generation (2 sets, incl. retries)"] = (sum(vp["generic"]["prompt"]) + sum(vp["diff"]["prompt"]),
                                                        sum(vp["generic"]["completion"]) + sum(vp["diff"]["completion"]))
    ctx_p = ctx_c = 0
    for t in COLL["Verified-fresh"]["tasks"]:
        rj = V / "pooled68/run_generic/tasks" / t / "A4/repro.json"
        if rj.exists():
            tk = json.loads(rj.read_text()).get("tokens") or {}
            ctx_p += tk.get("prompt_tokens", 0); ctx_c += tk.get("completion_tokens", 0)
    cost["context selection"] = (ctx_p, ctx_c)
    n = len(COLL["Verified-fresh"]["tasks"])
    P(f"ObliGate F(E_union,J), per task (n={n}); totals from run logs / per-task records:")
    tp = tc = 0
    for s, (p, c_) in cost.items():
        tp += p; tc += c_
        P(f"  {s:42s} prompt {p / n:9,.0f}  completion {c_ / n:7,.0f}  ${(p * PRICE_IN + c_ * PRICE_OUT) / n:.4f}")
    P(f"  {'TOTAL':42s} prompt {tp / n:9,.0f}  completion {tc / n:7,.0f}  ${(tp * PRICE_IN + tc * PRICE_OUT) / n:.4f}")
    runs = [len(vp[v]["cands"]) and None for v in ("generic", "diff")]
    ex = [x + 1 for v in ("generic", "diff") for x in vp[v]["cands"]]  # +1 base run per set
    P(f"  container executions per task (candidates + base, both sets): {sum(ex) / n:.1f} "
      f"(each executes ~{st.median(vp['generic']['n_obs'] + vp['diff']['n_obs']):g} probes)")
    tg = []
    for f in glob.glob(str(V / "pooled68/testgrad/*/result.json")):
        r = json.load(open(f)); t = Path(f).parent.name
        sp = sc = 0
        for l in open(Path(f).parent / "steps.jsonl"):
            s = json.loads(l); tk = s["tokens"] if isinstance(s["tokens"], dict) else ast.literal_eval(s["tokens"])
            sp += tk.get("prompt", 0); sc += tk.get("completion", 0)
        ch = r.get("checker") or {}
        if isinstance(ch, str):
            ch = {}
        sp += ch.get("prompt", 0); sc += ch.get("completion", 0)
        tg.append(dict(t=t, p=sp, c=sc, wall=float(r.get("wall_seconds", 0)), runs=int(r.get("test_runs", 0))))
    m = len(tg)
    P(f"\nTestGRAD reimpl, per task (n={m} tasks with a result):")
    P(f"  prompt {sum(x['p'] for x in tg) / m:9,.0f}  completion {sum(x['c'] for x in tg) / m:7,.0f}  "
      f"${sum(x['p'] * PRICE_IN + x['c'] * PRICE_OUT for x in tg) / m:.4f}; wall {st.mean(x['wall'] for x in tg):.0f} s; "
      f"test executions {st.mean(x['runs'] for x in tg):.1f}")
    tgu = json.load(open(V / "testgrad/spend.json"))
    P(f"  (TestGRAD 38-task run spend file: ${tgu['usd']}; pilot log $2.39; TestGRAD spend on 22 rest tasks ended at the $4.50 cap)")
    js["cost"] = {"obligate_per_task": {s: [p / n, c_ / n] for s, (p, c_) in cost.items()}, "n": n,
                  "testgrad": tg}
    P("\nWall clock for ObliGate is not instrumented per task (probe logs carry no timestamps).")
    out = "\n".join(rep)
    print(out)
    (R / "consistency_audit.txt").write_text(out + "\n")
    (R / "consistency_audit.json").write_text(json.dumps(js, indent=1, default=str))


if __name__ == "__main__":
    main()
