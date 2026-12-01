"""Offline re-aggregation of existing evidence (diagnosis for the method redesign, 2026-11-06). No LLM, no Docker.

Uses only probe outputs, checker verdicts and review scores already on disk. All tasks here were used before, so the
numbers are diagnostic, not evidence for a claim.
Arms (per selection set S):
  E      frozen probe evidence: -(rejections), checker + automatic preservation
  E_O    the same, only probes tagged with an obligation (no PRESERVE, no untagged/edge probes)
  J      review p_correct;  F(E,J) frozen rank fusion
  Lex(E,J)    E first, J only breaks ties
  Cons   behavioural consensus: mean share of the other candidates in S with the same output, over probes varying in S
  Lex(E,Cons), Lex(E_O,Cons), Lex(E_O,Cons,J)
Usage: python3 m4/redesign_offline.py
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
from v2_eval import N_SUBSETS, select  # noqa: E402

X = Path("/ARTIFACT/formalspec-paper/experiments")
ARMS = ["Random", "E", "E_O", "J", "F(E,J)", "Lex(E,J)", "Cons", "Lex(E,Cons)", "Lex(E_O,Cons)", "Lex(E_O,Cons,J)"]


def lex(*scores):
    """Lexicographic score: earlier signals dominate; None counts as lowest."""
    def key(c):
        return tuple((-1e18 if s.get(c) is None else s[c]) for s in scores)
    cs = list(scores[0])
    order = sorted({key(c) for c in cs})
    return {c: order.index(key(c)) for c in cs}


def task_arms(pd: Path, q: dict, J: dict, S: list[str]) -> dict:
    varying, rows, base, _ = load_probes(pd)
    lab = {c: rows[c]["label"] for c in S}
    E = {c: 0 for c in S}; EO = {c: 0 for c in S}; agree = {c: [] for c in S}
    for p in varying:
        out = {c: rows[c]["obs"][p]["out"] for c in S if rows[c]["status"] == "OK" and p in rows[c].get("obs", {})}
        if len(set(out.values())) >= 2:
            for c, o in out.items():
                others = [x for x in out if x != c]
                agree[c].append(sum(out[x] == o for x in others) / len(others))
        tag, b = base[p]["tag"], base[p]["out"]
        if tag == "PRESERVE" and b.startswith("RET "):
            ok, obligation = {b}, False
        elif p in q:
            ok, obligation = set(q[p]["checker_ok"]), tag.startswith("O")
        else:
            continue
        v = {c: o in ok for c, o in out.items()}
        if len(set(v.values())) < 2:
            continue
        for c, good in v.items():
            E[c] -= not good
            if obligation:
                EO[c] -= not good
    cons = {c: (st.mean(a) if a else 0.0) for c, a in agree.items()}
    Jx = {c: J.get(c) for c in S}
    sc = {"E": E, "E_O": EO, "J": Jx, "F(E,J)": fuse(E, Jx), "Lex(E,J)": lex(E, Jx), "Cons": cons,
          "Lex(E,Cons)": lex(E, cons), "Lex(E_O,Cons)": lex(EO, cons), "Lex(E_O,Cons,J)": lex(EO, cons, Jx)}
    out = {k: select(s, lab, S) for k, s in sc.items()}
    out["Random"] = st.mean(lab.values())
    return out


def boot(d):
    rng = random.Random(0)
    bs = sorted(st.mean(rng.choice(d) for _ in d) for _ in range(10000))
    return f"{st.mean(d):+.3f} [{bs[250]:+.3f}, {bs[9750]:+.3f}]"


def report(name, per):
    ts = list(per)
    print(f"\n== {name} (tasks {len(ts)})")
    for k in ARMS:
        print(f"  {k:16s} {st.mean(per[t][k] for t in ts):.3f}   vs Random {boot([per[t][k] - per[t]['Random'] for t in ts])}"
              f"   vs F(E,J) {boot([per[t][k] - per[t]['F(E,J)'] for t in ts])}")


def verified(name, run, oracle, judge):
    orc = by_task(str(oracle))
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(judge))}
    per = {}
    for t in json.load(open("/ARTIFACT/datasets/testgrad_setting/contested.json")):
        pd = run / "tasks" / t / "probes"
        _, rows, _, _ = load_probes(pd)
        S = sorted(rows)
        per[t] = task_arms(pd, orc.get(t, {}), {c: jd.get((t, c)) for c in S}, S)
    report(name, per)


def pro():
    D = X / "m4_decisive"
    orc = by_task(str(D / "test_oracle.jsonl"))
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(D / "test_judge.jsonl"))}
    per = {}
    for t in json.load(open(D / "test_done.json")):
        pd = D / "run" / "tasks" / t / "probes"
        if not (pd / "cands.jsonl").exists():
            continue
        _, rows, _, _ = load_probes(pd)
        bal = [c for c in rows if c[0] in "cw" and c[1:].isdigit() and int(c[1:]) < 8]
        C = sorted(c for c in bal if rows[c]["label"] == 1); W = sorted(c for c in bal if rows[c]["label"] == 0)
        if not C or not W:
            continue
        rng = random.Random(f"{t}-v2")
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(N_SUBSETS)]
        J = {c: jd.get((t, c)) for c in bal}
        rs = [task_arms(pd, orc.get(t, {}), J, sorted(S)) for S in subs]
        per[t] = {k: st.mean(r[k] for r in rs) for k in ARMS}
    report("Pro M4 test, Qwen (1 correct + 3 incorrect subsets)", per)


if __name__ == "__main__":
    verified("Verified M5, Qwen, no requirements", X / "m5_verified/run", X / "m5_verified/oracle.jsonl", X / "m5_verified/judge.jsonl")
    verified("Verified M7, Qwen, generated requirements", X / "m5_verified/run", X / "m7_genreq_verified/oracle.jsonl", X / "m7_genreq_verified/judge.jsonl")
    verified("Verified M8, GLM-5.1, generated requirements", X / "m8_glm_verified/run", X / "m8_glm_verified/oracle.jsonl", X / "m8_glm_verified/judge.jsonl")
    pro()
