"""Literal requirement coverage L (plan: formalspec-paper/experiments/m4_literal/PLAN.md). No LLM or Docker.

Usage: python3 m4/literal_eval.py <m4 dir> <task list json> <oracle jsonl> <judge jsonl>
"""
from __future__ import annotations

import json
import random
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import v1_task  # noqa: E402
from contract_eval import by_task  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from driver import sample_candidates  # noqa: E402
from eval import BALANCED, arm_scores, bootstrap, within_auc  # noqa: E402
from failure_eval import repo  # noqa: E402
from oracle import load_probes  # noqa: E402
from runner import strip_binary_hunks  # noqa: E402
from v2_eval import N_SUBSETS, evidence, select  # noqa: E402

REMOVE = re.compile(r"\b(remov(e|es|ed|ing)|delet(e|es|ed|ing)|drop(s|ped)?|eliminat(e|es|ed|ing)|no longer|stop using|get rid of|deprecat(e|es|ed|ing))\b", re.I)
REPLACE = re.compile(r"\breplac\w*\b(.*?)\bwith\b(.*)", re.I | re.S)
NON_SOURCE = re.compile(r"(^|/)(tests?|test_[^/]*|[^/]*_test\.[a-z]+|[^/]*\.test\.[a-z]+|reproduce[^/]*|repro[^/]*)(/|$)|\.(md|txt|rst)$")
STOP = {"e.g", "i.e", "etc"}


def tokens(text):
    t = set(re.findall(r"`([^`\n]{2,80})`", text)) | set(re.findall(r'"([^"\n]{3,80})"', text))
    t |= set(re.findall(r"(?<!\w)'([^'\n]{3,80})'(?!\w)", text))
    t |= set(re.findall(r"\b[a-z]+(?:_[a-z0-9]+)+\b", text)) | set(re.findall(r"\b[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]+)+\b", text))
    t |= set(re.findall(r"\b\w+\.\w+(?:\.\w+)*\b", text))
    return {x.strip() for x in t if len(x.strip()) >= 3 and x.strip().lower() not in STOP}


def obligations(req):
    """(tokens to add, tokens to remove) from the requirement text; a token claimed by both is dropped."""
    try:
        req = json.loads(req)
    except (TypeError, ValueError):
        pass
    add, rem = set(), set()
    for s in re.split(r"\n+|(?<=[.;])\s+(?=[A-Z*-])", str(req)):
        m = REPLACE.search(s)
        if m:
            rem |= tokens(m[1]); add |= tokens(s[:m.start()] + " " + m[2])
        elif REMOVE.search(s):
            rem |= tokens(s)
        else:
            add |= tokens(s)
    both = add & rem
    return add - both, rem - both


def lines(patch):
    patch, _ = strip_binary_hunks(patch)
    a, d = [], []
    for c in re.split(r"(?m)^(?=diff --git )", patch):
        m = re.match(r"diff --git a/(\S+) b/(\S+)", c)
        if m and NON_SOURCE.search(m[2]):
            continue
        a += [l[1:] for l in c.splitlines() if l.startswith("+") and not l.startswith("+++")]
        d += [l[1:] for l in c.splitlines() if l.startswith("-") and not l.startswith("---")]
    return "\n".join(a), "\n".join(d)


def coverage(req, patches):
    """Candidate -> share of pool-splitting obligations met; uses no labels."""
    add, rem = obligations(req)
    txt = {c: lines(p) for c, p in patches.items()}
    met = {("+", x): {c for c in patches if x in txt[c][0]} for x in add}
    met |= {("-", x): {c for c in patches if x in txt[c][1] and x not in txt[c][0]} for x in rem}
    split = [s for s in met.values() if 0 < len(s) < len(patches)]
    return {c: sum(c in s for s in split) / len(split) if split else 0.0 for c in patches}, len(split), len(add), len(rem)


def main():
    D, tasks = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    run = D / "run"
    orc = by_task(sys.argv[3])
    judge = {(r["instance_id"], r["cid"]): r for r in map(json.loads, Path(sys.argv[4]).open())}
    per, nsplit = {}, []
    for t in tasks:
        pd = run / "tasks" / t / "probes"
        rej, _ = evidence(pd, orc.get(t, {}))
        _, rows, _, _ = load_probes(pd)
        pat = {c["cid"]: c["patch"] for c in sample_candidates(t, run)}
        bal = [c for c in BALANCED if c in rows and c in pat]
        lab = {c: rows[c]["label"] for c in bal}
        L, n, _, _ = coverage(v1_task.load_task(t)["requirements"], {c: pat[c] for c in bal})
        nsplit.append(n)
        crows = [r for r in map(json.loads, (run / "tasks" / t / "candidates.jsonl").open()) if r["cid"] in BALANCED]
        A4 = arm_scores(run / "tasks" / t, crows)["A4_obligate"]
        J = {c: judge.get((t, c), {}).get("p_correct") for c in bal}
        E = {c: rej.get(c, 0) for c in bal}
        size = {c: len(lines(pat[c])[0].splitlines()) for c in bal}
        base = {"L": L, "J": J, "size": size, "A4": {c: A4.get(c) for c in bal}, "E": E}
        arms = {"F(E,J)": ("E", "J"), "F(A4,J)": ("A4", "J"), "F(L,J)": ("L", "J"), "F(size,J)": ("size", "J"),
                "F(L,F(E,J))": ("L", "E", "J"), "F(L,F(A4,J))": ("L", "A4", "J")}

        def score(k, S):
            if k in base:
                return {c: base[k][c] for c in S}
            p = arms[k]
            f = fuse({c: base[p[-2]][c] for c in S}, {c: base[p[-1]][c] for c in S})
            return fuse({c: base[p[0]][c] for c in S}, f) if len(p) == 3 else f
        rng = random.Random(f"{t}-v2")
        C, W = [c for c in bal if lab[c] == 1], [c for c in bal if lab[c] == 0]
        subs = [[rng.choice(C)] + rng.sample(W, min(3, len(W))) for _ in range(N_SUBSETS)]
        per[t] = {k: within_auc(score(k, bal), lab, BALANCED) for k in (*base, *arms)}
        per[t].update({f"sel:{k}": st.mean(select(score(k, S), lab, S) for S in subs) for k in (*base, *arms)})
    print(f"tasks {len(tasks)}; tasks with a splitting token {sum(n > 0 for n in nsplit)}; median splitting tokens {st.median(nsplit)}")
    print("arm            AUC [CI]                 selection")
    for k in ("size", "A4", "E", "J", "L", "F(size,J)", "F(A4,J)", "F(E,J)", "F(L,J)", "F(L,F(A4,J))", "F(L,F(E,J))"):
        x = [per[t][k] for t in tasks]; lo, hi = bootstrap(x)
        print(f"{k:14s} {st.mean(x):.3f} [{lo:.3f}, {hi:.3f}]   {st.mean(per[t]['sel:' + k] for t in tasks):.3f}")
    print("\nDifferences:")
    for a, b in (("L", "size"), ("L", "J"), ("F(L,J)", "J"), ("F(L,J)", "F(size,J)"), ("F(L,J)", "F(A4,J)"), ("F(L,F(E,J))", "F(E,J)"), ("F(L,F(A4,J))", "F(A4,J)")):
        x = [per[t][a] - per[t][b] for t in tasks]; lo, hi = bootstrap(x)
        print(f"  {a} - {b}: {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    print("\nPer repository (F(L,J) - J):")
    pos = 0
    for r in ("ansible", "openlibrary", "qutebrowser"):
        ts = [t for t in tasks if repo(t) == r]
        if len(ts) < 3:
            continue
        x = [per[t]["F(L,J)"] - per[t]["J"] for t in ts]; lo, hi = bootstrap(x); pos += st.mean(x) > 0
        print(f"  {r} n={len(ts)}: L {st.mean(per[t]['L'] for t in ts):.3f}, J {st.mean(per[t]['J'] for t in ts):.3f}, gain {st.mean(x):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    g = st.mean(per[t]["F(L,J)"] - per[t]["J"] for t in tasks)
    print(f"\nGo rule: F(L,J) - J {g:+.3f}, positive repositories {pos}: {'GO' if g >= 0.02 and pos >= 2 else 'NO GO'}")


if __name__ == "__main__":
    main()
