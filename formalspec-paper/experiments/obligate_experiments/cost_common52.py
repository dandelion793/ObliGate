"""End-to-end cost of ObliGate restricted to the 52 Verified-fresh tasks that TestGRAD completed (zero LLM cost).
Probe generation tokens and container executions are exact per task (gen.json, cands.jsonl). Requirement generation,
checker and review are logged only as run totals; their per-task share is estimated by apportioning each stage's total
over its calls (requirement calls from the genreq logs, one checker call per queried probe, one review call per candidate).
Usage: python3 obligate_experiments/cost_common52.py -> results/cost_common52.{txt,json}
"""
import ast, glob, json, os, re, statistics as st
from pathlib import Path

X = Path("/ARTIFACT/formalspec-paper/experiments"); V = X / "v3_frozen"; R = X / "obligate_experiments/results"
PIN, POUT = 0.40e-6, 1.20e-6
T = json.load(open(V / "fresh_tasks.json"))
TG = sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(str(V / "pooled68/testgrad/*/result.json")))
assert set(TG) <= set(T) and len(TG) == 52


def spend(f):
    return ast.literal_eval(re.findall(r"spend:? (\{.*\})", open(f).read())[-1])


def calls_req():
    c = {}
    for f in ("genreq.log", "genreq38.log"):
        for m in re.finditer(r"\[done\] (\S+) reqs \d+ calls (\d+)", open(V / f).read()):
            c[m[1]] = int(m[2])
    return c


def calls_oracle():
    c = {}
    for v in ("generic", "diff"):
        for l in open(V / f"pooled68/oracle_{v}.jsonl"):
            c[json.loads(l)["instance_id"]] = c.get(json.loads(l)["instance_id"], 0) + 1
    return c


def calls_judge():
    c = {}
    for l in open(V / "pooled68/judge.jsonl"):
        t = json.loads(l)["instance_id"]; c[t] = c.get(t, 0) + 1
    return c


stages = {"requirement list": (["genreq.log", "genreq38.log"], calls_req()),
          "checker": (["oracle_generic.log", "oracle_diff.log", "oracle38_generic.log", "oracle38_diff.log"], calls_oracle()),
          "review": (["judge.log", "judge38.log"], calls_judge())}
per = {t: {"prompt": 0.0, "completion": 0.0, "exec": 0} for t in T}
miss = {}
for s, (fs, calls) in stages.items():
    p = sum(spend(V / f)["prompt"] for f in fs); c = sum(spend(V / f)["completion"] for f in fs)
    n = sum(calls.get(t, 0) for t in T); miss[s] = [t for t in T if t not in calls]
    for t in T:
        per[t]["prompt"] += p * calls.get(t, 0) / n; per[t]["completion"] += c * calls.get(t, 0) / n
gen = {t: 0 for t in T}
for v in ("generic", "diff"):
    for t in T:
        d = V / f"pooled68/run_{v}/tasks/{t}/probes"
        r = json.loads((d / "gen.json").read_text()); tk = r["tokens"] if isinstance(r["tokens"], dict) else ast.literal_eval(r["tokens"])
        per[t]["prompt"] += tk.get("prompt_tokens", 0); per[t]["completion"] += tk.get("completion_tokens", 0)
        gen[t] += tk.get("prompt_tokens", 0)
        per[t]["exec"] += sum(1 for _ in open(d / "cands.jsonl")) + 1
tg = {}
for t in TG:
    d = V / "pooled68/testgrad" / t; r = json.load(open(d / "result.json")); sp = sc = 0
    for l in open(d / "steps.jsonl"):
        s = json.loads(l); tk = s["tokens"] if isinstance(s["tokens"], dict) else ast.literal_eval(s["tokens"])
        sp += tk.get("prompt", 0); sc += tk.get("completion", 0)
    ch = r.get("checker") if isinstance(r.get("checker"), dict) else {}
    sp += ch.get("prompt", 0); sc += ch.get("completion", 0)
    tg[t] = {"prompt": sp, "completion": sc, "exec": int(r.get("test_runs", 0)), "wall": float(r.get("wall_seconds", 0))}
usd = lambda d: d["prompt"] * PIN + d["completion"] * POUT
out = {}
for name, S in (("all68", T), ("common52", TG)):
    out[name] = {"n": len(S), "prompt": st.mean(per[t]["prompt"] for t in S), "completion": st.mean(per[t]["completion"] for t in S),
                 "gen_prompt": st.mean(gen[t] for t in S), "usd": st.mean(usd(per[t]) for t in S), "exec": st.mean(per[t]["exec"] for t in S)}
out["testgrad52"] = {"n": 52, "prompt": st.mean(v["prompt"] for v in tg.values()), "completion": st.mean(v["completion"] for v in tg.values()),
                     "usd": st.mean(usd(v) for v in tg.values()), "exec": st.mean(v["exec"] for v in tg.values()), "wall": st.mean(v["wall"] for v in tg.values())}
out["ratio_usd_common52"] = out["testgrad52"]["usd"] / out["common52"]["usd"]
out["tasks_missing_calls"] = miss
txt = json.dumps(out, indent=1)
print(txt)
(R / "cost_common52.json").write_text(txt + "\n"); (R / "cost_common52.txt").write_text(txt + "\n")
