"""Verified hard-negative analysis (plan: obligate_experiments/PLAN_hard_negative.md). Offline.
Usage: VERIFIED=1 python3 m4/hard_negative.py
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
from composition import load  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from driver import sample_candidates  # noqa: E402
from stage2_offline import CRASH, added_lines, size  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import CONTESTED, X, boot, score  # noqa: E402

V = X / "v3_dev"; F3 = X / "v3_frozen"
RES = {}
FEATS = {"size": +1, "similarity": -1, "crashes": +1, "consensus": -1, "E": -1, "J": -1}  # sign: larger*sign = more suspicious


def item_stats(r, S, patches):
    lab = {c: r["lab"][c] for c in S}; J = {c: r["J"][c] for c in S}
    Es = [score(S, rows, varying, ver, lab)[0] for varying, rows, base, ver in r["parts"]]
    E = {c: sum(e[c] for e in Es) for c in S}; F = fuse(E, J)
    pw = {k: 1 - v for k, v in {"E": select(E, lab, S), "J": select(J, lab, S), "F": select(F, lab, S)}.items()}
    ft = [c for c in S if F[c] == max(F.values())]; et = {c for c in S if E[c] == max(E.values())}; jt = {c for c in S if J[c] == max(J.values())}
    mech = {"E-induced": 0.0, "J-induced": 0.0, "jointly": 0.0, "fusion": 0.0}
    for w in ft:
        if lab[w]:
            continue
        inE, inJ = w in et, w in jt
        mech["jointly" if inE and inJ else "E-induced" if inE else "J-induced" if inJ else "fusion"] += 1 / len(ft)
    # label-free features
    crashes = {c: 0 for c in S}; agree = {c: [] for c in S}
    for varying, rows, base, ver in r["parts"]:
        for p in base:
            o = {c: rows[c]["obs"].get(p, {}).get("out") for c in S if rows[c]["status"] == "OK"}
            if base[p]["out"].startswith("RET"):
                for c, x in o.items():
                    m = re.match(r"EXC ([A-Za-z_][\w.]*)", x or "")
                    if m and m.group(1).split(".")[-1] in CRASH:
                        crashes[c] += 1
            if p in varying and len(set(o.values())) > 1:
                for c in o:
                    others = [d for d in o if d != c]
                    agree[c].append(sum(o[d] == o[c] for d in others) / len(others))
    al = {c: added_lines(patches.get(c, "")) for c in S}
    sim = {c: st.mean((len(al[c] & al[d]) / len(al[c] | al[d])) if (al[c] | al[d]) else 1.0 for d in S if d != c) for c in S}
    f = {c: {"size": size(patches.get(c, "")), "similarity": sim[c], "crashes": crashes[c],
             "consensus": st.mean(agree[c]) if agree[c] else 1.0, "E": E[c], "J": J[c]} for c in S}
    deceptive = [c for c in S if not lab[c] and c in et and c in jt]
    return {"pw": pw, "mech": mech, "feat": f, "lab": lab, "deceptive": len(deceptive)}


def auc_lone(st_):
    lab = st_["lab"]; w = [c for c in lab if not lab[c]]
    if len(w) != 1:
        return None
    w = w[0]; out = {}
    for k, sg in FEATS.items():
        v = [1.0 if st_["feat"][w][k] * sg > st_["feat"][c][k] * sg else 0.5 if st_["feat"][w][k] == st_["feat"][c][k] else 0.0 for c in lab if lab[c]]
        out[k] = st.mean(v)
    return out


def report(name, items_by_task, kset):
    print(f"\n== {name}")
    for k in kset:
        its = {t: [x for x in v if sum(x["lab"].values()) == k] for t, v in items_by_task.items()}
        its = {t: v for t, v in its.items() if v}
        if not its:
            continue
        chance = 1 - k / 4
        pw = {s: st.mean(st.mean(x["pw"][s] for x in v) for v in its.values()) for s in ("E", "J", "F")}
        mech = {m: st.mean(st.mean(x["mech"][m] for x in v) for v in its.values()) for m in ("E-induced", "J-induced", "jointly", "fusion")}
        dec = st.mean(st.mean(x["deceptive"] > 0 for x in v) for v in its.values())
        d = [st.mean(x["pw"]["F"] for x in v) - chance for v in its.values()]
        m, lo, hi = boot(d)
        RES.setdefault(name, {})[str(k)] = {"n": len(its), "pw": pw, "chance": chance, "mech": mech, "dec": dec}
        print(f"  k={k} tasks {len(its)}: P(incorrect first) E {pw['E']:.3f} J {pw['J']:.3f} F {pw['F']:.3f} (chance {chance:.2f}); "
              f"F - chance {m:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        tot = sum(mech.values())
        print(f"       wrong-winner mechanism (share of F's wrong mass {tot:.3f}): " +
              ", ".join(f"{a} {b / tot:.0%}" if tot else f"{a} -" for a, b in mech.items()) + f"; deceptive-patch items {dec:.0%}")
        if k == 3:
            fm = {"incorrect": {}, "correct": {}}
            for kk in FEATS:
                fm["incorrect"][kk] = st.mean(st.mean(st.mean(x["feat"][c][kk] for c in x["lab"] if not x["lab"][c]) for x in v) for v in its.values())
                fm["correct"][kk] = st.mean(st.mean(st.mean(x["feat"][c][kk] for c in x["lab"] if x["lab"][c]) for x in v) for v in its.values())
            print("       feature means incorrect vs correct: " + ", ".join(f"{kk} {fm['incorrect'][kk]:.2f}/{fm['correct'][kk]:.2f}" for kk in FEATS))
            res = {}
            for kk in FEATS:
                per = [st.mean(a[kk] for a in (auc_lone(x) for x in v) if a) for v in its.values()]
                m, lo, hi = boot(per); res[kk] = (m, lo, hi)
            RES[name]["auc"] = {kk: list(v) for kk, v in res.items()}
            print("       within-task AUC (lone incorrect more suspicious): " + ", ".join(f"{kk} {m:.2f} [{lo:.2f},{hi:.2f}]" for kk, (m, lo, hi) in res.items()))
            return {"pwF_minus_chance": None, "auc": res}
    return None


def main():
    out = {}
    for name, sets, judge, tl, run0 in (
            ("Verified dev 92", [(V / "run_generic", V / "oracle_generic.jsonl"), (V / "run_diff", V / "oracle_diff.jsonl")], X / "m7_genreq_verified/judge.jsonl", CONTESTED, V / "run_generic"),
            ("Verified fresh 68", [(F3 / "run_generic", F3 / "pooled68/oracle_generic.jsonl"), (F3 / "run_diff", F3 / "pooled68/oracle_diff.jsonl")], F3 / "pooled68/judge.jsonl", json.load(open(F3 / "fresh_tasks.json")), F3 / "run_generic")):
        D = load(sets, judge, tl, False)
        items = {}
        for t, r in D.items():
            if len(r["pool"]) == 4 and sum(r["lab"].values()) in (2, 3):
                patches = {c["cid"]: c["patch"] for c in sample_candidates(t, run0)}
                items[t] = [item_stats(r, r["pool"], patches)]
        out[name] = report(name, items, (2, 3))
    tasks = json.load(open(X / "m4_decisive/test_done.json"))
    D = load([(X / "m4_decisive/run", X / "m4_decisive/test_oracle.jsonl"), (V / "run_diff_pro", V / "oracle_diff_pro.jsonl")], X / "m4_decisive/test_judge.jsonl", tasks, True)
    items = {}
    for t, r in D.items():
        C = [c for c in r["pool"] if r["lab"][c]]; W = [c for c in r["pool"] if not r["lab"][c]]
        if len(C) < 3 or len(W) < 3:
            continue
        patches = {c["cid"]: c["patch"] for c in sample_candidates(t, X / "m4_decisive/run")}
        rng = random.Random(f"comp-{t}"); rng.shuffle(C); rng.shuffle(W)
        items[t] = []
        for k in (2, 3):
            for i in range(20):
                S = sorted({C[(i * k + j) % len(C)] for j in range(k)} | {W[(i * (4 - k) + j) % len(W)] for j in range(4 - k)})
                if len(S) == 4:
                    items[t].append(item_stats(r, S, patches))
    out["Pro"] = report("Pro same-task recompositions (20 subsets/task/k)", items, (2, 3))
    dv, df = out["Verified dev 92"]["auc"], out["Verified fresh 68"]["auc"]
    ok_feat = [k for k in FEATS if dv[k][1] > 0.5 and df[k][0] > 0.5]
    print(f"\nFeatures meeting rule (2): {ok_feat or 'none'}")
    (X / "obligate_experiments/results/hard_negative.json").write_text(json.dumps(RES, indent=1))


if __name__ == "__main__":
    main()
