"""Stronger-model pilot C (PLAN_crossmethod.md, amendment C1). 5 Verified dev tasks; M1 checker swap, M2 review swap,
M3 offline fusion. Hard stop at $2 on a conservative price counter. Outputs only to new files.
Usage (from leakfree_v2, with keys sourced): python3 m4/pilot_models.py [--dry]
"""
from __future__ import annotations

import json
import os
import random
import re
import statistics as st
import sys
from pathlib import Path

os.environ["VERIFIED"] = "1"
os.environ["M7_REQUIREMENTS"] = "/ARTIFACT/formalspec-paper/experiments/m7_genreq_verified/requirements.json"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import verified_task  # noqa: E402
verified_task.install()
import run_pipeline as rp  # noqa: E402
import oracle  # noqa: E402
import llm_judge  # noqa: E402
import gen_repro  # noqa: E402
import v1_task  # noqa: E402
from eval import BALANCED  # noqa: E402
from dev_adjudication_eval import fuse  # noqa: E402
from v2_eval import select  # noqa: E402
from v3_eval import CONTESTED, X, rows_by_task, score, verdicts  # noqa: E402
from openai import OpenAI  # noqa: E402

MODEL = "deepseek-v4-pro"; CAP = 2.0; PIN, POUT = 15e-6, 60e-6
OUT = X / "obligate_experiments/results"; V = X / "v3_dev"
SETS = {"generic": (V / "run_generic", V / "oracle_generic.jsonl"), "diff": (V / "run_diff", V / "oracle_diff.jsonl")}
JUDGE0 = X / "m7_genreq_verified/judge.jsonl"; CANDS = X / "m7_genreq_verified/run/candidates"
USE = {"prompt": 0, "completion": 0, "calls": 0, "fail": 0}


class Stop(Exception):
    pass


def cost():
    return USE["prompt"] * PIN + USE["completion"] * POUT


def call(messages, model=None, temperature=0.2, max_tokens=4096):
    if cost() >= CAP:
        raise Stop()
    c = OpenAI(api_key=os.environ["QWEN_API_KEY"], base_url=rp._QWEN_BASE_URL)
    r = c.chat.completions.create(model=MODEL, messages=messages, temperature=temperature, max_tokens=max(max_tokens, 8000))
    u = r.usage; USE["prompt"] += u.prompt_tokens; USE["completion"] += u.completion_tokens; USE["calls"] += 1
    return r.choices[0].message.content or ""


def pick_tasks():
    jd = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(JUDGE0))}
    q = {v: rows_by_task(o, False) for v, (_, o) in SETS.items()}
    info = []
    for t in sorted(CONTESTED):
        Es, lab, nq = {}, None, 0
        for v, (run, _) in SETS.items():
            pd = run / "tasks" / t / "probes"
            if not (pd / "cands.jsonl").exists():
                break
            varying, rows, base, ver = verdicts(pd, q[v].get(t, {}), 0)
            pool = sorted(rows); lab = {c: rows[c]["label"] for c in pool}
            Es[v] = score(pool, rows, varying, ver, lab)[0]; nq += len(q[v].get(t, {}))
        else:
            pool = sorted(Es["generic"]); E = {c: Es["generic"][c] + Es["diff"][c] for c in pool}
            J = {c: jd.get((t, c)) if jd.get((t, c)) is not None else 0.5 for c in pool}
            tE = {c for c in pool if E[c] == max(E.values())}; tJ = {c for c in pool if J[c] == max(J.values())}
            info.append((t, sum(lab.values()), nq, tE != tJ))
    chosen = []
    for k in (1, 2, 3):
        t = next((x for x in info if x[1] == k and x[2] >= 2 and x[0] not in chosen), None)
        if t:
            chosen.append(t[0])
    for x in info:
        if len(chosen) >= 5:
            break
        if x[3] and x[0] not in chosen:
            chosen.append(x[0])
    return chosen, {x[0]: x for x in info}


def main():
    dry = "--dry" in sys.argv
    tasks, info = pick_tasks()
    print("tasks:", [(t, info[t][1], info[t][2], info[t][3]) for t in tasks], flush=True)
    if dry:
        return
    rp._call_llm = call
    m1, m2, stopped = [], [], False
    try:
        for t in tasks:
            inst = v1_task.load_task(t)
            ledger = "\n".join(f"- {o['id']}: {o['text']}" for o in gen_repro._obligations(inst["requirements"])) or "(none)"
            for v, (run, ofile) in SETS.items():
                pd = run / "tasks" / t / "probes"
                varying, rows, base, sources = oracle.load_probes(pd)
                for r0 in (json.loads(l) for l in open(ofile)):
                    if r0["instance_id"] != t:
                        continue
                    p = r0["probe"]
                    outs = sorted({rows[c]["obs"][p]["out"] for c in BALANCED if c in rows and p in rows[c].get("obs", {})})
                    r = oracle.query(inst, ledger, p, base[p]["tag"], sources.get(p, ""), base[p]["out"], outs, True)
                    m1.append({"instance_id": t, "set": v, **r, "checker_ok_qwen": r0["checker_ok"]})
        for t in tasks:
            inst = v1_task.load_task(t)
            pools = json.loads((CANDS / f"{t}.json").read_text())
            rng = random.Random(f"{t}-seed0"); c, w = pools["correct"][:], pools["incorrect"][:]; rng.shuffle(c); rng.shuffle(w)
            for cid, lab, p in [(f"c{i}", 1, x) for i, x in enumerate(c[:8])] + [(f"w{i}", 0, x) for i, x in enumerate(w[:8])]:
                j = llm_judge.judge(inst, p)
                m2.append({"instance_id": t, "cid": cid, "label": lab, "p_correct": j.get("p_correct")})
    except Stop:
        stopped = True
    (OUT / "pilot_models_m1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in m1))
    (OUT / "pilot_models_m2.jsonl").write_text("".join(json.dumps(r) + "\n" for r in m2))

    # analysis
    jd0 = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in map(json.loads, open(JUDGE0))}
    jd1 = {(r["instance_id"], r["cid"]): r.get("p_correct") for r in m2}
    q0 = {v: rows_by_task(o, False) for v, (_, o) in SETS.items()}
    q1 = {v: {} for v in SETS}
    for r in m1:
        q1[r["set"]].setdefault(r["instance_id"], {})[r["probe"]] = {"checker_ok": r["checker_ok"]}
    rep = []; P = lambda *a: (rep.append(" ".join(str(x) for x in a)), print(*a, flush=True))
    changed = sum(set(r["checker_ok"]) != set(r["checker_ok_qwen"]) for r in m1)
    P(f"model {MODEL}; calls {USE['calls']}; tokens prompt {USE['prompt']:,} completion {USE['completion']:,}; "
      f"cost (conservative counter) ${cost():.3f}; stopped by cap: {stopped}")
    P(f"M1 checker calls {len(m1)}; accepted-set changed {changed}/{len(m1)}; empty acceptance {sum(not r['checker_ok'] for r in m1)}")
    for t in tasks:
        res = {}
        for arm in ("M0", "M1", "M2", "M3"):
            qq = q1 if arm in ("M1", "M3") else q0; jj = jd1 if arm in ("M2", "M3") else jd0
            Es, lab = {}, None
            for v, (run, _) in SETS.items():
                pd = run / "tasks" / t / "probes"
                qsrc = qq[v].get(t, {}) if arm in ("M1", "M3") else q0[v].get(t, {})
                varying, rows, base, ver = verdicts(pd, qsrc, 0)
                pool = sorted(rows); lab = {c: rows[c]["label"] for c in pool}
                Es[v] = score(pool, rows, varying, ver, lab)[0]
            pool = sorted(Es["generic"]); E = {c: Es["generic"][c] + Es["diff"][c] for c in pool}
            J = {c: jj.get((t, c)) if jj.get((t, c)) is not None else 0.5 for c in pool}
            res[arm] = (select(fuse(E, J), lab, pool), E, J)
        jr0 = sorted(res["M0"][2], key=lambda c: -res["M0"][2][c]); jr2 = sorted(res["M2"][2], key=lambda c: -res["M2"][2][c])
        P(f"  {t} (k={info[t][1]}): F accuracy M0 {res['M0'][0]:.2f} M1 {res['M1'][0]:.2f} M2 {res['M2'][0]:.2f} M3 {res['M3'][0]:.2f}; "
          f"J top Qwen {jr0[0]} vs new {jr2[0]}; E Qwen {res['M0'][1]} new {res['M1'][1]}")
    calls_per_task = USE["calls"] / max(len(tasks), 1); usd_per_task = cost() / max(len(tasks), 1)
    P(f"projection (conservative counter): {calls_per_task:.1f} calls/task, ${usd_per_task:.3f}/task -> 40 tasks ${40 * usd_per_task:.2f}, 60 tasks ${60 * usd_per_task:.2f}")
    (OUT / "pilot_models.txt").write_text("\n".join(rep) + "\n")
    (OUT / "pilot_models.json").write_text(json.dumps({"model": MODEL, "use": USE, "cost_conservative": cost(), "stopped": stopped,
                                                       "tasks": tasks}, indent=1))


if __name__ == "__main__":
    main()
