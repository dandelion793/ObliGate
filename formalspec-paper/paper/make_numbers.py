"""Generate every number in the paper from raw result files (claim traceability).

Writes generated/numbers.tex (\\newcommand macros) and generated/*.tex tables, plus
generated/provenance.json mapping each macro to its source file. Rerun after any new result.
"""
import glob, json, statistics as st
from collections import Counter
from datetime import datetime
from pathlib import Path

E = Path("/ARTIFACT/formalspec-paper/experiments/m3_pilot10")
OUT = Path(__file__).resolve().parent / "generated"
OUT.mkdir(exist_ok=True)
JOBS = ["mini-qwen", "mini-qwen-s2", "mini-qwen-s3", "mini-qwen-s4"]
macros, prov = {}, {}


def m(name, value, src):
    macros[name] = value
    prov[name] = src


def short(iid):
    a, b = iid.removeprefix("instance_").split("__", 1)
    return f"{b.split('-')[0]}-{b.split('-')[1][:6]}"


tasks = [l.strip() for l in open(E / "ids.txt") if l.strip()]
m("NTasks", len(tasks), "experiments/m3_pilot10/ids.txt")

# ---- RQ1: test validity -------------------------------------------------------------
gold = {json.loads(l)["instance_id"]: json.loads(l) for l in open(E / "repro_vs_gold.jsonl") if l.startswith("{")}
repro = {t: json.loads((E / "runs" / t / "repro" / "repro.json").read_text()) for t in tasks}
# A test file whose module fails to import collects 0 tests; pytest's JUnit then reports one
# "collection failure" record that the m3 run (commit 2f731e3) counted as a kept test. Reclassify
# post hoc from the stored base-commit output: such tasks have NO usable obligation tests.
def collected(t_):
    import re as _re
    mm = _re.search(r"collected (\d+) items?", (E / "runs" / t_ / "repro" / "repro_output.txt").read_text())
    return int(mm.group(1)) if mm else 0
usable = [t_ for t_ in tasks if collected(t_) > 0 and repro[t_]["fail_on_base"]]
unusable = [t_ for t_ in tasks if t_ not in usable]
m("TasksCollectionError", len(unusable), "runs/*/repro/repro_output.txt (collected 0 items)")
m("CollectionErrorTasks", ", ".join("\\texttt{" + short(t_) + "}" for t_ in unusable), "runs/*/repro/repro_output.txt")
kept = sum(gold[t_]["kept"] for t_ in usable)
valid = sum(gold[t_]["kept_pass_with_gold"] for t_ in usable)
m("KeptTests", kept, "repro_vs_gold.jsonl restricted to usable tasks (runs/*/repro/repro_output.txt: collected > 0)")
m("ValidTests", valid, "repro_vs_gold.jsonl restricted to usable tasks (runs/*/repro/repro_output.txt: collected > 0)")
m("ValidPct", f"{100*valid/kept:.0f}", "repro_vs_gold.jsonl")
m("TasksWithTests", len(usable), "runs/*/repro (usable = collected > 0 and >=1 kept)")
m("TasksOneValid", sum(1 for t_ in usable if gold[t_]["kept_pass_with_gold"] > 0), "repro_vs_gold.jsonl")
m("TasksAllValid", sum(1 for t_ in usable if gold[t_]["kept_pass_with_gold"] == gold[t_]["kept"]), "repro_vs_gold.jsonl")
m("WrongReasonDiscarded", sum(len(repro[t].get("wrong_reason", [])) for t in tasks), "runs/*/repro/repro.json")
m("SecondAttempts", sum(1 for t in tasks if repro[t].get("attempt", 1) > 1), "runs/*/repro/repro.json")
_med = st.median(len(repro[t].get("regression_tests", [])) for t in tasks)
m("RegrTestsMedian", f"{_med:g}", "runs/*/repro/repro.json")
gen_tok = [repro[t].get("tokens", {}).get("total_tokens", 0) for t in tasks]
m("GenTokensMean", f"{st.mean(gen_tok)/1000:.1f}k", "runs/*/repro/repro.json (tokens)")

vrows = []
for t_ in tasks:
    g = gold[t_]; r = repro[t_]
    import re as _re
    n_def = len(_re.findall(r"^\s*def test_", (E / "runs" / t_ / "repro" / "repro_test.py").read_text(), _re.M))
    if t_ in usable:
        kept_s, valid_s = str(g["kept"]), str(g["kept_pass_with_gold"])
    else:
        kept_s, valid_s = "0$^\\dagger$", "--"
    vrows.append(f"{short(t_)} & {n_def} & {collected(t_)} & {kept_s} & {valid_s} & {len(r.get('regression_tests', []))} \\\\")
(OUT / "table_validity.tex").write_text("\n".join(vrows) + "\n")

# ---- RQ2: discrimination + selection --------------------------------------------------
rep = json.loads((E / "bestk_report.json").read_text())
m("NCand", rep["n_candidates"], "bestk_report.json"); m("NCandResolved", rep["n_resolved_candidates"], "bestk_report.json")
m("NCandWrong", rep["n_candidates"] - rep["n_resolved_candidates"], "bestk_report.json")
m("TasksAllWrong", sum(1 for v in rep["per_task"].values() if not any(r for (_s, r, _a, _b) in v)), "bestk_report.json per_task")
m("TasksMixed", sum(1 for v in rep["per_task"].values() if 0 < sum(r for (_s, r, _a, _b) in v) < len(v)), "bestk_report.json per_task")
m("PassOne", f'{rep["pass@1 (mean) = random selection"]:.1f}', "bestk_report.json")
m("OracleK", rep["oracle pass@k"], "bestk_report.json")
m("SelOurs", f'{rep["selection"]["obligation + regression (ours)"]:.1f}', "bestk_report.json")
m("SelObl", f'{rep["selection"]["obligation tests only"]:.1f}', "bestk_report.json")
m("SelRegr", f'{rep["selection"]["regression only"]:.1f}', "bestk_report.json")
m("AucOurs", f'{rep["auc"]["obligation + regression (ours)"]:.3f}', "bestk_report.json")
m("AucObl", f'{rep["auc"]["obligation tests only"]:.3f}', "bestk_report.json")
m("AucRegr", f'{rep["auc"]["regression only"]:.3f}', "bestk_report.json")
cands = [(t, s, r, rp, rg) for t, v in rep["per_task"].items() for (s, r, rp, rg) in v]
def frac(x): a, b = map(int, x.split("/")); return a / b if b else 0.0
tp = sum(1 for c in cands if c[2] and frac(c[3]) > 0); fp = sum(1 for c in cands if not c[2] and frac(c[3]) > 0)
fn = sum(1 for c in cands if c[2] and frac(c[3]) == 0)
m("AcceptTP", tp, "bestk_report.json per_task"); m("AcceptFP", fp, "bestk_report.json per_task"); m("AcceptFN", fn, "bestk_report.json per_task")
allpass_correct = sum(1 for c in cands if c[2] and frac(c[3]) == 1.0)
allpass_wrong = sum(1 for c in cands if not c[2] and frac(c[3]) == 1.0)
m("AllPassAcceptTP", allpass_correct, "bestk_report.json per_task"); m("AllPassAcceptFP", allpass_wrong, "bestk_report.json per_task")
# within-task AUC over mixed tasks (the deployment-relevant ranking)
def within_auc(col):
    pairs = wins = 0.0
    for v in rep["per_task"].values():
        pos = [frac(x[col]) for x in v if x[1]]; neg = [frac(x[col]) for x in v if not x[1]]
        for a in pos:
            for b in neg:
                pairs += 1; wins += (a > b) + 0.5 * (a == b)
    return wins / pairs if pairs else float("nan")
m("WithinAucObl", f"{within_auc(2):.2f}", "bestk_report.json per_task (mixed tasks)")
def within_auc_comb():
    pairs = wins = 0.0
    for v in rep["per_task"].values():
        sc = lambda x: frac(x[2]) + 0.5 * frac(x[3])
        pos = [sc(x) for x in v if x[1]]; neg = [sc(x) for x in v if not x[1]]
        for a in pos:
            for b in neg:
                pairs += 1; wins += (a > b) + 0.5 * (a == b)
    return wins / pairs
m("WithinAucOurs", f"{within_auc_comb():.2f}", "bestk_report.json per_task (mixed tasks), score o+0.5r")
m("WithinAucRegr", f"{within_auc(3):.2f}", "bestk_report.json per_task (mixed tasks)")
p_all = 1.0
for v in rep["per_task"].values():
    k_ = sum(x[1] for x in v)
    if 0 < k_ < len(v):
        p_all *= k_ / len(v)
m("RandomHitsAllPct", f"{100*p_all:.1f}", "bestk_report.json per_task")
cand_unusable = sum(len(rep["per_task"][t_]) for t_ in unusable)
ucands = [c for c in cands if c[0] in usable]
def auc_list(f):
    pos = [f(c) for c in ucands if c[2]]; neg = [f(c) for c in ucands if not c[2]]
    return sum((a > b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg))
m("UAucObl", f"{auc_list(lambda c: frac(c[3])):.3f}", "bestk_report.json per_task, usable tasks only")
m("UAucRegr", f"{auc_list(lambda c: frac(c[4])):.3f}", "bestk_report.json per_task, usable tasks only")
m("UAucOurs", f"{auc_list(lambda c: frac(c[3]) + 0.5*frac(c[4])):.3f}", "bestk_report.json per_task, usable tasks only")
m("UCand", len(ucands), "bestk_report.json per_task, usable tasks only")
m("UCandResolved", sum(1 for c in ucands if c[2]), "bestk_report.json per_task, usable tasks only")
m("UCandWrong", sum(1 for c in ucands if not c[2]), "bestk_report.json per_task, usable tasks only")
m("UAnyTP", sum(1 for c in ucands if c[2] and frac(c[3]) > 0), "usable tasks, accept if any obligation test passes")
m("UAnyFP", sum(1 for c in ucands if not c[2] and frac(c[3]) > 0), "usable tasks, accept if any obligation test passes")
m("UAllTP", sum(1 for c in ucands if c[2] and frac(c[3]) == 1.0), "usable tasks, accept if all obligation tests pass")
m("UAllFP", sum(1 for c in ucands if not c[2] and frac(c[3]) == 1.0), "usable tasks, accept if all obligation tests pass")
m("CandOnUnusable", cand_unusable, "bestk_report.json per_task")
regr_all_pass_wrong = sum(1 for c in cands if not c[2] and c[4].split("/")[1] != "0" and frac(c[4]) == 1.0)
m("RegrAllPassWrong", regr_all_pass_wrong, "bestk_report.json per_task")

rows = []
for t in tasks:
    v = rep["per_task"][t]
    cells = " & ".join(("\\textbf{" if r else "") + f"{rp}\\,/\\,{rg}" + ("}" if r else "") for (_s, r, rp, rg) in v)
    rows.append(f"{short(t)} & {cells} \\\\")
(OUT / "table_candidates.tex").write_text("\n".join(rows) + "\n")

# ---- RQ3: as a repair pipeline ---------------------------------------------------------
gf = json.loads((E / "graded_full.json").read_text())
m("LFResolved", sum(1 for v in gf.values() if v == 1.0), "graded_full.json")
gn_path = E / "graded_no-contract.json"
if gn_path.exists():
    gn = json.loads(gn_path.read_text())
    m("LFNoContractResolved", sum(1 for v in gn.values() if v == 1.0), "graded_no-contract.json")
else:
    m("LFNoContractResolved", "\\pending{n/a}", "pending")
lf_rows = [json.loads(l) for l in open(E / "results_full.jsonl")]
lf_tok = [(r.get("repro_tokens") or {}).get("total_tokens", 0) + (r.get("pipeline_tokens") or {}).get("total_tokens", 0) for r in lf_rows]
m("LFTokensMean", f"{st.mean(lf_tok)/1000:.0f}k", "results_full.jsonl")
m("LFTimeMean", f"{st.mean(r['elapsed_s'] for r in lf_rows)/60:.1f}", "results_full.jsonl elapsed_s")

# ---- baseline per-sample stats -----------------------------------------------------------
res_s, tin, tcache, tout, wall = [], [], [], [], []
for j in JOBS:
    n_res = 0
    for rj in glob.glob(str(E / "baseline" / "harbor_jobs" / f"{j}-regrade" / "instance_*" / "result.json")):
        r = json.load(open(rj)); n_res += ((r.get("verifier_result") or {}).get("rewards") or {}).get("reward") == 1.0
    res_s.append(n_res)
    for rj in glob.glob(str(E / "baseline" / "harbor_jobs" / j / "instance_*" / "result.json")):
        r = json.load(open(rj)); a = r.get("agent_result") or {}
        if a.get("n_input_tokens") is None:
            missing_usage = globals().get("missing_usage", 0) + 1; globals()["missing_usage"] = missing_usage
        else:
            tin.append(a["n_input_tokens"]); tcache.append(a.get("n_cache_tokens") or 0); tout.append(a.get("n_output_tokens") or 0)
        ex = r.get("agent_execution") or {}
        if ex.get("started_at") and ex.get("finished_at"):
            wall.append((datetime.fromisoformat(ex["finished_at"].replace("Z", "+00:00")) - datetime.fromisoformat(ex["started_at"].replace("Z", "+00:00"))).total_seconds())
m("BaseResolvedPerSample", ", ".join(map(str, res_s)), "baseline/harbor_jobs/*-regrade")
m("BaseRunsWithUsage", len(tin), "baseline/harbor_jobs/*/result.json agent_result (non-null usage)")
m("BaseRunsTotal", len(tin) + globals().get("missing_usage", 0), "baseline/harbor_jobs/*/result.json")
m("BaseInTokMean", f"{st.mean(tin)/1000:.0f}k" if tin else "\\pending{n/a}", "baseline/harbor_jobs/*/result.json agent_result (runs with usage)")
m("BaseCachePct", f"{100*sum(tcache)/sum(tin):.0f}" if tin else "\\pending{n/a}", "baseline/harbor_jobs/*/result.json agent_result")
m("BaseOutTokMean", f"{st.mean(tout)/1000:.1f}k" if tout else "\\pending{n/a}", "baseline/harbor_jobs/*/result.json agent_result")
m("BaseWallMean", f"{st.mean(wall)/60:.1f}" if wall else "\\pending{n/a}", "baseline/harbor_jobs/*/result.json agent_execution")

# ---- M4 v2 study design (facts only; test-set results are added once test_result.txt exists) ----
D = Path("/ARTIFACT/formalspec-paper/experiments/m4_decisive")
dev_t, test_t = json.loads((D / "dev_tasks.json").read_text()), json.loads((D / "test_tasks.json").read_text())
repo_of = lambda t: t.split("__")[1].split("-")[0]
def pool(ts):
    out = []
    for t in ts:
        c = json.loads((D / "run" / "candidates" / f"{t}.json").read_text())
        out.append((min(8, len(c["correct"])), min(8, len(c["incorrect"]))))
    return out
m("NAllTasks", len(json.loads((D / "tasks.json").read_text())), "experiments/m4_decisive/tasks.json")
m("NDevTasks", len(dev_t), "experiments/m4_decisive/dev_tasks.json")
m("NDevAnsible", sum(repo_of(t) == "ansible" for t in dev_t), "experiments/m4_decisive/dev_tasks.json")
m("NDevOpenlibrary", sum(repo_of(t) == "openlibrary" for t in dev_t), "experiments/m4_decisive/dev_tasks.json")
m("NTestTasks", len(test_t), "experiments/m4_decisive/test_tasks.json")
for r_, name in (("qutebrowser", "NTestQute"), ("openlibrary", "NTestOpenlibrary"), ("ansible", "NTestAnsible")):
    m(name, sum(repo_of(t) == r_ for t in test_t), "experiments/m4_decisive/test_tasks.json")
ps = pool(test_t)
m("NTestFullPool", sum(a == 8 and b == 8 for a, b in ps), "run/candidates/*.json (test tasks, capped at 8+8)")
m("TestMeanCorrect", f"{st.mean(a for a, _ in ps):.1f}", "run/candidates/*.json (test tasks, capped at 8)")
m("TestMeanIncorrect", f"{st.mean(b for _, b in ps):.1f}", "run/candidates/*.json (test tasks, capped at 8)")

# ---- M4 v2 results: parsed from the frozen evaluation outputs -------------------------------
import re as _re2
ARM = {"A2_n40": "Atwo", "A3_n8": "Athree", "A4": "Afour", "J": "Judge", "E": "Ev", "F(A4,J)": "FAfour", "F(E,J)": "FEv"}
def parse_eval(path, pre):
    txt = (D / path).read_text()
    for a, n in ARM.items():
        mo = _re2.search(r"^" + _re2.escape(a) + r"\s+([0-9.]+) \[([0-9.]+), ([0-9.]+)\]\s+([0-9.]+) \[([0-9.]+), ([0-9.]+)\]", txt, _re2.M)
        m(f"{pre}Auc{n}", mo[1], path); m(f"{pre}AucCI{n}", f"[{mo[2]}, {mo[3]}]", path)
        m(f"{pre}Sel{n}", mo[4], path); m(f"{pre}SelCI{n}", f"[{mo[5]}, {mo[6]}]", path)
    for key, n in (("F(E,J)       - F(A4,J)", "Primary"), ("sel:F(E,J)   - sel:F(A4,J)", "PrimarySel"), ("F(E,J)       - J", "OverJudge"),
                   ("F(E,J)       - A2_n40", "OverAtwo"), ("A4           - A2_n40", "AfourAtwo"), ("F(A4,J)      - A4", "HybridGain"),
                   ("sel:F(E,J)   - sel:A2_n40", "SelOverAtwo")):
        mo = _re2.search(_re2.escape(key) + r"\s+([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", txt)
        m(f"{pre}Diff{n}", mo[1].replace("-", "$-$"), path); m(f"{pre}DiffCI{n}", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), path)
    return txt
ttxt = parse_eval("test_result.txt", "T")
parse_eval("v2_eval_on_dev.txt", "D")
mo = _re2.search(r"tasks (\d+) / (\d+) \(missing (\d+)\); primary (\d+); qutebrowser timeout rate ([0-9.]+)", ttxt)
m("TN", mo[4], "test_result.txt"); m("TQuteTimeout", mo[5], "test_result.txt")
m("TMissing", len(test_t) - int(mo[4]), "test_tasks.json minus test_result.txt")
mo = _re2.search(r"informative probe evidence: (\d+)/(\d+)", ttxt); m("TEvidenceTasks", mo[1], "test_result.txt")
for r_, n in (("ansible", "Ans"), ("openlibrary", "Ol"), ("qutebrowser", "Qb")):
    mo = _re2.search(r_ + r"\s+n=(\d+)\s+A2_n40 ([0-9.]+)\s+A4 ([0-9.]+)\s+J ([0-9.]+)\s+F\(A4,J\) ([0-9.]+)\s+F\(E,J\) ([0-9.]+)\s+gain ([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]\s+evidence (\d+)/", ttxt)
    for k, v in zip(("N", "Atwo", "Afour", "Judge", "FAfour", "FEv"), mo.groups()):
        m(f"R{n}{k}", v, "test_result.txt per repository")
    m(f"R{n}Gain", mo[7].replace("-", "$-$"), "test_result.txt per repository")
    m(f"R{n}GainCI", f"[{mo[8]}, {mo[9]}]".replace("-", "$-$"), "test_result.txt per repository")
    m(f"R{n}Evidence", mo[10], "test_result.txt per repository")
# post-hoc evidence analysis
ph = (D / "test_posthoc.txt").read_text()
for r_, n in (("ansible", "Ans"), ("openlibrary", "Ol"), ("qutebrowser", "Qb"), ("ALL", "All")):
    f_ = _re2.search(r"^" + r_ + r" (.+)$", ph, _re2.M)[1].split()
    m(f"Post{n}Rej", f_[4], "test_posthoc.txt"); m(f"Post{n}Prec", f_[5], "test_posthoc.txt"); m(f"Post{n}Caught", f"{100*float(f_[9]):.0f}", "test_posthoc.txt")
    if r_ == "ALL":
        m("PostDiffering", f_[1], "test_posthoc.txt"); m("PostInformative", f_[3], "test_posthoc.txt")
_w = _c = 0
for t in json.loads((D / "test_done.json").read_text()):
    for l in open(D / "run" / "tasks" / t / "candidates.jsonl"):
        _r = json.loads(l); _w += _r["label"] == 0; _c += _r["label"] == 1
m("TIncorrectShare", f"{_w/(_w+_c):.2f}", "run/tasks/*/candidates.jsonl (balanced pool, test)")
m("DevCheckerPrec", _re2.search(r"^checker\s+\d+\s+\d+%\s+\d+\s+\d+\s+([0-9.]+)", (D / "stage_b_result.txt").read_text(), _re2.M)[1], "stage_b_result.txt")
# per-test diagnosis
dg = (D / "test_diagnosis_candidates.txt").read_text()
for pre, blk in (("D", dg.split("test\n")[0]), ("T", dg.split("test\n")[1].split("\n")[0])):
    cnt = {k: int(v) for k, v in _re2.findall(r"'(\w+)': '[0-9.]+% \((\d+)\)'", blk)}
    tot = sum(cnt.values())
    m(f"{pre}TestsTotal", tot, "test_diagnosis_candidates.txt")
    m(f"{pre}TestsStrict", f"{100*(cnt.get('overstrict_all_fail',0)+cnt.get('overstrict_some_correct_fail',0))/tot:.0f}", "test_diagnosis_candidates.txt")
    m(f"{pre}TestsWeak", f"{100*cnt.get('weak_all_pass',0)/tot:.0f}", "test_diagnosis_candidates.txt")
    m(f"{pre}TestsDisc", f"{100*cnt.get('discriminative_correct_all_pass_some_wrong_fail',0)/tot:.0f}", "test_diagnosis_candidates.txt")
# costs (tokens per test task)
_n = int(macros["TN"])
def spend(f):
    return [int(x) for x in _re2.findall(r"'(?:prompt|completion)': (\d+)", (D / f).read_text())[-2:]]
_j = sum(spend("test_judge.log")) - sum(spend("dev_judge.log"))
_o = sum(json.loads((D / "run" / "spend_dev_oracle.json").read_text())[k] for k in ("prompt", "completion")) - sum(spend("oracle.log"))
m("CostJudge", f"{_j/_n/1000:.0f}k", "test_judge.log minus dev_judge.log")
m("CostChecker", f"{_o/_n/1000:.0f}k", "run/spend_dev_oracle.json minus dev Stage B")
_pp = (D / "test_posthoc.txt").read_text()
for k, n in (("probe gen", "CostProbe"), ("A4", "CostAfour"), ("Agentless", "CostAgentless")):
    _v = int(_re2.search(r"^" + k + r" tokens/task mean (\d+)", _pp, _re2.M)[1])
    m(n, f"{_v/1000:.0f}k", "test_posthoc.txt")
    if n == "CostProbe":
        _v_probe = _v
    if n == "CostAfour":
        _v_afour = _v
m("CostObligate", f"{(_j/_n + _o/_n + _v_probe)/1000:.0f}k", "probe + checker + review tokens per task")
m("CostHybrid", f"{(_j/_n + _v_afour)/1000:.0f}k", "requirement tests + review tokens per task")
# development exploration
_a = (D / "dev_adjudication_result.txt").read_text()
mo = _re2.search(r"F\(A8_adj_full,J\)\s+- F\(A4,J\)\s+([+-][0-9.]+)\s+\[([+-][0-9.]+), ([+-][0-9.]+)\]", _a)
m("XAdj", mo[1], "dev_adjudication_result.txt"); m("XAdjCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), "dev_adjudication_result.txt")
_b = (D / "stage_b_result.txt").read_text()
mo = _re2.search(r"E_req\+pres\s+- E_checker\+pres\s+([+-][0-9.]+)\s+\[([+-][0-9.]+), ([+-][0-9.]+)\]", _b)
m("XBlind", mo[1].replace("-", "$-$"), "stage_b_result.txt"); m("XBlindCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), "stage_b_result.txt")
mo = _re2.search(r"E_req\+pres\s+- E_forced\+pres\s+([+-][0-9.]+)\s+\[([+-][0-9.]+), ([+-][0-9.]+)\]", _b)
m("XAbstain", mo[1], "stage_b_result.txt"); m("XAbstainCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), "stage_b_result.txt")
_c3 = (D / "stage_c_result.txt").read_text()
mo = _re2.search(r"VoI - Random AUBC\s+([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", _c3)
m("XVoi", mo[1], "stage_c_result.txt"); m("XVoiCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), "stage_c_result.txt")
mo = _re2.search(r"n_diff\s+([0-9.]+)", _c3); m("XDiffProbes", f"{float(mo[1]):.1f}", "stage_c_result.txt")
mo = _re2.search(r"Tier - VoI full\s+([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", _c3)
m("XTier", mo[1].replace("-", "$-$"), "stage_c_result.txt"); m("XTierCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), "stage_c_result.txt")

# contract checking (exploration, experiments/m4_contract)
_cr = (D.parent / "m4_contract" / "dev_result.txt").read_text()
mo = _re2.search(r"^ALL\s+([0-9.]+)\s+([0-9.]+) n=\s*(\d+) tasks=(\d+)\s+[0-9.]+ n=\s*\d+ tasks=\d+\s+([0-9.]+) n=\s*(\d+) tasks=(\d+)", _cr, _re2.M)
m("DIncorrectShare", f"{float(mo[1]):.2f}", "m4_contract/dev_result.txt"); m("XContractPrec", mo[2], "m4_contract/dev_result.txt")
m("XContractRej", mo[3], "m4_contract/dev_result.txt"); m("XContractTasks", mo[4], "m4_contract/dev_result.txt"); m("XContractCheckerRej", mo[6], "m4_contract/dev_result.txt")
mo = _re2.search(r"^F\(Ec,J\)\s+([0-9.]+) \[", _cr, _re2.M); m("XContractAuc", mo[1], "m4_contract/dev_result.txt")
mo = _re2.search(r"F\(Ec,J\)\s+- F\(Echk,J\)\s+([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", _cr)
m("XContract", mo[1].replace("-", "$-$"), "m4_contract/dev_result.txt"); m("XContractCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), "m4_contract/dev_result.txt")

# invalid-probe filters (exploration, experiments/m4_probefilter)
_fr = (D.parent / "m4_probefilter" / "dev_result.txt").read_text(); _fs = "m4_probefilter/dev_result.txt"
for _a, _n in (("none", "None"), (r"S\+O\+R", "All")):
    mo = _re2.search(rf"^{_a}\s+\d+\s+\d+\s+(\d+)\s+([0-9.]+)\s+\d+\s+[0-9.]+\s+([0-9.]+) \[", _fr, _re2.M)
    m(f"XFilter{_n}Rej", mo[1], _fs); m(f"XFilter{_n}Prec", mo[2], _fs); m(f"XFilter{_n}Auc", mo[3], _fs)
for _a, _n in (("S", "S"), ("O", "O"), ("R", "R"), (r"S\+O\+R", "All")):
    mo = _re2.search(rf"^  {_a}\s+removed\s+(\d+)\s+of which on wrong patches\s+\d+\s+precision ([0-9.]+)", _fr, _re2.M)
    m(f"XRemoved{_n}", mo[1], _fs); m(f"XRemoved{_n}Prec", mo[2], _fs)
mo = _re2.search(r"E1 precision S\+O\+R - none ([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", _fr)
m("XFilterPrecDiff", mo[1].replace("-", "$-$"), _fs); m("XFilterPrecCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), _fs)
mo = _re2.search(r"E2 F\(S\+O\+R\) - F\(none\) ([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", _fr)
m("XFilter", mo[1].replace("-", "$-$"), _fs); m("XFilterCI", f"[{mo[2]}, {mo[3]}]".replace("-", "$-$"), _fs)

# failure analysis on one definition (post hoc, experiments/failure_analysis)
_fa = (D.parent / "failure_analysis" / "result.txt").read_text(); _fs = "failure_analysis/result.txt"
for _g, _n in (("dev ALL", "FDev"), ("test ALL", "FTest"), ("test ansible", "FAns"), ("test openlibrary", "FOl"), ("test qutebrowser", "FQb")):
    f_ = next(l for l in _fa.splitlines() if l.startswith(_g + " ")).replace(_g, "g").split()
    m(f"{_n}Share", f_[2], _fs); m(f"{_n}Prec", f_[4], _fs); m(f"{_n}Lift", f_[5], _fs)
    m(f"{_n}WrongHit", f"{100*float(f_[6]):.0f}", _fs); m(f"{_n}CorrectHit", f"{100*float(f_[7]):.0f}", _fs)
    m(f"{_n}RejWrong", f_[8], _fs); m(f"{_n}RejCorrect", f_[9], _fs)
    m(f"{_n}Rho", f_[10].lstrip("+").replace("-", "$-$"), _fs)

# label audit pre-annotation by two LLMs, no human review yet (experiments/label_audit)
_la = (D.parent / "label_audit" / "compare_result.txt").read_text(); _fs = "label_audit/compare_result.txt"
mo = _re2.search(r"cases (\d+); agreement .*kappa ([0-9.]+)", _la); m("LACases", mo[1], _fs); m("LAKappa", mo[2], _fs)
_lc = _re2.findall(r"label correct\s+PATCH_WRONG (\d+)/(\d+)", _la); assert len(_lc) == 2 and _lc[0] == _lc[1]
m("LAPatchWrong", _lc[0][0], _fs); m("LACorrectCases", _lc[0][1], _fs)

# ===================== v3: RQ3 (composition) and RQ4 (evidence utility) =====================
import random as _rnd
_R = Path("/ARTIFACT/formalspec-paper/experiments/obligate_experiments/results")
_K = {1: "One", 2: "Two", 3: "Three"}
f3 = lambda x: f"{x:.3f}"
sg = lambda x: (f"+{x:.3f}" if x >= 0 else f"$-${-x:.3f}")
pct = lambda x: f"{100 * x:.0f}\\%"

_c = json.load(open(_R / "composition.json")); _fs = "obligate_experiments/results/composition.json"
for k in (1, 2, 3):
    p_ = _c["pro"][str(k)]
    m(f"CompProAcc{_K[k]}", f3(p_["acc"]["F(E_union,J)"]), _fs)
    m(f"CompProLift{_K[k]}", sg(p_["lift"]["F(E_union,J)"]), _fs)
    m(f"CompProNormLift{_K[k]}", sg(p_["normlift"]), _fs)
    for nm, key in (("Vdev", "Verified dev 92"), ("Vfresh", "Verified fresh 68")):
        v_ = _c["verified"][key][str(k)]
        m(f"Comp{nm}Lift{_K[k]}", sg(v_["lift"]["F(E_union,J)"]), _fs); m(f"Comp{nm}N{_K[k]}", v_["n"], _fs)
d_ = _c["pro_diff"]["F(E_union,J)"]
m("CompProDiff", sg(d_["mean"]), _fs); m("CompProDiffLo", sg(d_["lo"]), _fs); m("CompProDiffHi", sg(d_["hi"]), _fs)
m("CompProPos", d_["pos"], _fs); m("CompProN", d_["n"], _fs)
for sel, nm in (("E_union", "EU"), ("F(E_generic,J)", "FG"), ("J", "J")):
    m(f"CompProDiff{nm}", sg(_c["pro_diff"][sel]["mean"]), _fs)
for nm, key in (("Vdev", "Verified dev 92"), ("Vfresh", "Verified fresh 68")):
    v_ = _c["ver_diff"][key]; m(f"Comp{nm}Diff", sg(v_["mean"]), _fs); m(f"Comp{nm}DiffLo", sg(v_["lo"]), _fs); m(f"Comp{nm}DiffHi", sg(v_["hi"]), _fs)
    r_ = _c["reweight"][key]; m(f"Reweight{nm}Pred", sg(r_["pred"]), _fs); m(f"Reweight{nm}Obs", sg(r_["obs"]), _fs); m(f"Reweight{nm}Share", pct(r_["share"]), _fs)
m("CompVdevNormLiftThree", sg(_c["verified"]["Verified dev 92"]["3"]["normlift"]), _fs)

_h = json.load(open(_R / "hard_negative.json")); _fs = "obligate_experiments/results/hard_negative.json"
for nm, key in (("Vdev", "Verified dev 92"), ("Vfresh", "Verified fresh 68"), ("Pro", "Pro same-task recompositions (20 subsets/task/k)")):
    a_ = _h[key]["auc"]; m(f"HNJAUC{nm}", f"{a_['J'][0]:.2f}", _fs); m(f"HNConsAUC{nm}", f"{a_['consensus'][0]:.2f}", _fs)
    mech = _h[key]["3"]["mech"]; tot = sum(mech.values())
    m(f"HNJointShare{nm}", pct(mech["jointly"] / tot) if tot else "--", _fs)

_e = json.load(open(_R / "efcs_summary.json")); _fs = "obligate_experiments/results/efcs_summary.json"
m("EfcsBaseAcc", f3(_e["B1"]["accuracy_B0"]), _fs); m("EfcsBTwoAcc", f3(_e["B2"]["accuracy_with_arm"]), _fs); m("EfcsBOneAcc", f3(_e["B1"]["accuracy_with_arm"]), _fs)
pct1 = lambda x: f"{100 * x:.1f}\\%"
m("EfcsBTwoDiffRate", pct1(_e["B2"]["valid_differing_per_valid_probe"]), _fs); m("EfcsBOneDiffRate", pct1(_e["B1"]["valid_differing_per_valid_probe"]), _fs)
m("EfcsBTwoHelp", _e["B2"]["helpful"], _fs); m("EfcsBTwoHarm", _e["B2"]["harmful"], _fs); m("EfcsBOneHelp", _e["B1"]["helpful"], _fs); m("EfcsBOneHarm", _e["B1"]["harmful"], _fs)

_u = json.load(open(_R / "evidence_utility.json")); _fs = "obligate_experiments/results/evidence_utility.json"
rows_ = []
for key, lbl in (("A", "+diff-targeted over generic (Verified dev, 92)"), ("B1", "+EFCS B1 over both sets (20)"), ("B2", "+EFCS B2 over both sets (20)")):
    u_ = _u[key]; pt = u_["per_type"]; c_, f_, x_ = pt["correct-elimination"], pt["false-elimination"], pt["mixed"]
    rows_.append(f"{lbl} & {f3(u_['base'])} & {c_['n']} / {f_['n']} / {x_['n']} & {c_['changes']}, {sg(c_['mean_delta'])} & "
                 f"{f_['changes']}, {sg(f_['mean_delta'])} & {f3(u_['all'])} & {f3(u_['without_false'])} \\\\")
(OUT / "table_evidence_utility.tex").write_text("\n".join(rows_) + "\n")
macros["TableEvidenceUtilityRows"] = "\n".join(rows_); prov["TableEvidenceUtilityRows"] = _fs

_b = json.load(open(_R / "stage2_b.json")); _fs = "obligate_experiments/results/stage2_b.json"
_bk = {k: v for k, v in _b.items()}
b1 = next(v for k, v in _bk.items() if "B1" in k); b2 = next(v for k, v in _bk.items() if "B2" in k); a4 = next(v for k, v in _bk.items() if k.startswith("A"))
m("DCFalseLeaderCorrectBOne", pct(b1["false"]["leader_correct"]), _fs); m("DCFalseEffectBOne", sg(b1["false"]["effect"]), _fs)
m("DCFalseEffectBTwo", sg(b2["false"]["effect"]), _fs); m("DCFalseCorrobBOne", b1["false"]["corrob"], _fs); m("DCFalseCritBOne", b1["false"]["critical"], _fs)
m("DCCorrectLeaderWrongA", pct(1 - a4["correct"]["leader_correct"]), _fs); m("DCCorrectEffectA", sg(a4["correct"]["effect"]), _fs)
m("DCPolicyMTwoBOne", f3(b1["policies"]["M2"]), _fs); m("DCPolicyMOneBOne", f3(b1["policies"]["M1"]), _fs)

# break-even table: recomputed from per-task curves with the same bootstrap as m4/comp_reliability_x2.py
_x = json.load(open(_R / "comp_reliability_x2.json")); _fs = "obligate_experiments/results/comp_reliability_x2.json (v2: uniform tie-break of the leader)"
QS = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
def _be(c):
    if c[0] >= 0: return "<0.3"
    for i in range(1, len(QS)):
        if c[i - 1] < 0 <= c[i]: return QS[i - 1] + (QS[i] - QS[i - 1]) * (-c[i - 1]) / (c[i] - c[i - 1])
    return ">0.9"
def _show(b): return "$<$0.3" if b == "<0.3" else ("$>$0.9" if b == ">0.9" else f"{b:.2f}")
rows_ = []; FIG = []
for src, name in (("Pro", "Pro recomposition"), ("Verified dev", "Verified dev"), ("Verified fresh", "Verified fresh")):
    cells = []
    for k in (1, 2, 3):
        for tg in ("random", "leader"):
            curves = [v[f"{k}|{tg}"] for v in _x[src].values() if f"{k}|{tg}" in v]
            mean = [st.mean(c[i] for c in curves) for i in range(len(QS))]
            rng = _rnd.Random(f"{name}-{k}-{tg}"); bs = []
            for _ in range(2000):
                smp = [rng.choice(curves) for _ in curves]; bs.append(_be([st.mean(c[i] for c in smp) for i in range(len(QS))]))
            num = sorted(b if not isinstance(b, str) else (0.0 if b == "<0.3" else 1.0) for b in bs)
            lo, hi = num[len(num) // 40], num[-len(num) // 40 - 1]
            sh = lambda z: "$<$0.3" if z == 0.0 else ("$>$0.9" if z == 1.0 else f"{z:.2f}")
            be = _be(mean); cells.append(f"{_show(be)} [{sh(lo)}, {sh(hi)}]")
            num_be = 0.3 if be == "<0.3" else (0.9 if be == ">0.9" else be)
            flag = "below" if be == "<0.3" else ("above" if be == ">0.9" else "in")
            FIG.append((src.replace(" ", ""), k, tg, num_be, max(lo, 0.3), 0.3 if hi == 0.0 else min(hi, 0.9), flag))
            tag = f"BE{src.replace(' ', '').replace('Verified', 'V')}{_K[k]}{'Rand' if tg == 'random' else 'Lead'}"
            m(tag, _show(be), _fs)
        ns = len([v for v in _x[src].values() if f"{k}|random" in v])
        m(f"BE{src.replace(' ', '').replace('Verified', 'V')}N{_K[k]}", ns, _fs)
    rows_.append(f"{name} & " + " & ".join(cells) + " \\\\")
(OUT / "table_breakeven.tex").write_text("\n".join(rows_) + "\n")
for tg in ("random", "leader"):
    lines = ["src k x q lo hi qin qbel errp errm"]
    off = {"Pro": -0.12, "Verifieddev": 0.0, "Verifiedfresh": 0.12}
    for src_, k, t_, q_, lo_, hi_, fl in FIG:
        if t_ == tg:
            qin = "nan" if fl == "below" else f"{q_:.3f}"; qbel = f"{q_:.3f}" if fl == "below" else "nan"
            lines.append(f"{src_} {k} {k + off[src_]:.2f} {q_:.3f} {lo_:.3f} {hi_:.3f} {qin} {qbel} {hi_ - q_:.3f} {q_ - lo_:.3f}")
    (OUT / f"fig_breakeven_{tg}.dat").write_text("\n".join(lines) + "\n")
# decision impact of added evidence (evidence_utility.json): selection-changing units by type, rest = no change
lines = ["setting y n benef harm mixedflip nochange"]
for key, lbl, yy in (("A", "S4", 2), ("B1", "EFCS-B1", 1), ("B2", "EFCS-B2", 0)):
    pt = _u[key]["per_type"]; c_, f_, x_ = pt["correct-elimination"], pt["false-elimination"], pt["mixed"]
    nochg = _u[key]["units"] - c_["changes"] - f_["changes"] - x_["changes"]
    n_ = _u[key]["units"]; m(f"ImpactN{lbl.replace('EFCS-B1', 'BOne').replace('EFCS-B2', 'BTwo').replace('S4', 'SFour')}", n_, _fs)
    lines.append(f"{lbl} {yy} {n_} {100 * c_['changes'] / n_:.1f} {100 * f_['changes'] / n_:.1f} {100 * x_['changes'] / n_:.1f} {100 * nochg / n_:.1f}")
(OUT / "fig_impact.dat").write_text("\n".join(lines) + "\n")
macros["TableBreakevenRows"] = "\n".join(rows_); prov["TableBreakevenRows"] = _fs

# ===================== v3 final: RQ1 main table, RQ2 funnel, cost, collections, requirement ablation =====================
import re as _re3
_q = json.load(open(_R / "rq1_main.json")); _fs = "obligate_experiments/results/rq1_main.json (m4/rq1_main.py)"
_CN = {"Pro": "Pro", "Verified dev": "Vdev", "Verified fresh": "Vfresh", "DeepSWE": "Dswe"}
_AR = {"Random": "Rand", "J": "J", "E_generic": "Eg", "F(E_generic,J)": "FEg", "E_union": "Eu", "F(E_union,J)": "FEu"}
ci = lambda t: f"[{sg(t[1])}, {sg(t[2])}]"
rows_ = []; _ROWS_PENDING = []
for name, nm in _CN.items():
    d_ = _q[name]
    m(f"{nm}N", d_["n"], _fs); m(f"{nm}CovU", d_["cov"]["union"], _fs); m(f"{nm}CovG", d_["cov"]["generic"], _fs)
    for a, an in _AR.items():
        m(f"{nm}{an}", f3(d_["mean"][a]), _fs)
    for key, kn in (("F(E_union,J) - Random", "FEuRand"), ("F(E_union,J) - J", "FEuJ"), ("F(E_generic,J) - Random", "FEgRand"),
                    ("E_union - Random", "EuRand"), ("J - Random", "JRand"), ("F(E_union,J) - E_union", "FEuEu")):
        m(f"{nm}D{kn}", sg(d_[key][0]), _fs); m(f"{nm}D{kn}CI", ci(d_[key]), _fs)
    m(f"{nm}NLFEu", sg(d_["normlift"]["F(E_union,J)"]), _fs); m(f"{nm}NLEu", sg(d_["normlift"]["E_union"]), _fs)
    tg_ = d_.get("TestGRAD")
    if tg_:
        m(f"{nm}TG", f3(tg_["acc"]), _fs + " <- " + tg_["src"]); m(f"{nm}TGN", tg_["n"], _fs)
    role = "dev" if d_["role"] == "development" else "indep."
    tgc = (f3(tg_["acc"]) + ("$^\\ddagger$" if tg_["n"] != d_["n"] else "")) if tg_ else "--"
    fe = d_["F(E_union,J) - Random"]
    _ROWS_PENDING.append((name, nm, role, d_, tgc, fe))
# Addendum P (PLAN_v58b_offline.md): power of the frozen runs, derived from existing H1 CIs
_pro_gain = _q["Pro"]["F(E_union,J) - Random"][0]
for _n, _nm in (("Verified fresh", "Vfresh"), ("DeepSWE", "Dswe")):
    _m, _lo, _hi = _q[_n]["F(E_union,J) - Random"]
    m(f"{_nm}MDE", f3(2.80 * (_hi - _lo) / 3.92), _fs + " (Addendum P)")
    assert _hi < _pro_gain, _n
_FROZ = {}
for nm, f in (("Vfresh", "v3_frozen/pooled68_result_v2.txt"), ("Dswe", "v3_deepswe/result.txt")):
    txt = (_R.parent.parent / f).read_text()
    _FROZ[nm] = [_re3.search(rf"^{h}: .*-> (NOT CONFIRMED|CONFIRMED|CONSISTENT)", txt, _re3.M)[1].lower() for h in ("H1", "H2", "H3")]
for name, nm, role, d_, tgc, fe in _ROWS_PENDING:
    if role == "dev":
        concl = "CI excludes 0" if fe[1] > 0 else "CI includes 0"
    else:
        v_ = _FROZ[nm]
        concl = f"H1--H3 {v_[0]}" if len(set(v_)) == 1 else (f"H1, H2 {v_[0]}; H3 {v_[2]}" if v_[0] == v_[1] else f"H1 {v_[0]}; H2 {v_[1]}; H3 {v_[2]}")
    rows_.append(f"{name} & {role} & {d_['n']} & {f3(d_['mean']['Random'])} & {f3(d_['mean']['J'])} & {f3(d_['mean']['E_generic'])} & "
                 f"{f3(d_['mean']['F(E_generic,J)'])} & {f3(d_['mean']['E_union'])} & \\textbf{{{f3(d_['mean']['F(E_union,J)'])}}} & {tgc} & "
                 f"{sg(fe[0])} {ci(fe)} & {concl} \\\\")
(OUT / "table_rq1.tex").write_text("\n".join(rows_) + "\n")
macros["TableRQOneRows"] = "\n".join(rows_); prov["TableRQOneRows"] = _fs
# frozen verdicts (pre-registered rules), parsed from the frozen result files
for nm, f, hs in (("Vfresh", "v3_frozen/pooled68_result_v2.txt", ("H1", "H2", "H3")), ("Dswe", "v3_deepswe/result.txt", ("H1", "H2", "H3"))):
    txt = (_R.parent.parent / f).read_text()
    for h in hs:
        mo = _re3.search(rf"^{h}: .*-> (NOT CONFIRMED|CONFIRMED|CONSISTENT)", txt, _re3.M)
        m(f"{nm}{h.replace('1', 'One').replace('2', 'Two').replace('3', 'Three')}Verdict", mo[1].lower(), f)
# cross-collection funnel (union of both probe sets)
rows_ = []
for name, nm in _CN.items():
    fu = _q[name]["funnel"]; tot = {k: fu["generic"][k] + fu["diff"][k] for k in fu["generic"]}
    hs = tot["helpful"] / max(tot["helpful"] + tot["harmful"], 1)
    m(f"{nm}FunProbes", f"{tot['probes']:,}".replace(",", "{,}"), _fs); m(f"{nm}FunVary", pct1(tot["varying"] / tot["probes"]), _fs)
    m(f"{nm}FunRaised", pct(tot["base_raised"] / tot["probes"]), _fs); m(f"{nm}FunHelp", pct(hs), _fs)
    m(f"{nm}FunInfPerTask", f"{tot['informative'] / _q[name]['n']:.1f}", _fs)
    rows_.append(f"{name} & {tot['probes']:,} & {pct(tot['base_raised'] / tot['probes'])} & {pct1(tot['varying'] / tot['probes'])} & "
                 f"{tot['informative'] / _q[name]['n']:.1f} & {_q[name]['cov']['union']}/{_q[name]['n']} & {pct(hs)} \\\\".replace(",", "{,}"))
macros["TableFunnelRows"] = "\n".join(rows_); prov["TableFunnelRows"] = _fs
(OUT / "table_funnel.tex").write_text("\n".join(rows_) + "\n")
# Verified dev line-level funnel (Experiment A, reach instrumented)
_v = json.load(open(_R / "verified_summary.json")); _fs = "obligate_experiments/results/verified_summary.json"
for key, nm in (("Original", "Gen"), ("S4", "Diff")):
    v_ = _v[key]
    for k_, kn in (("n_all", "All"), ("n_valid", "Valid"), ("n_reach", "Reach"), ("n_reach_diff", "ReachDiff"), ("n_diff", "Differ"),
                   ("n_judged", "Judged"), ("n_helpful", "Helpful"), ("n_harmful", "Harmful"), ("tasks_with_valid_diff", "TasksDiff")):
        m(f"FA{nm}{kn}", f"{v_[k_]:,}".replace(",", "{,}"), _fs)
    m(f"FA{nm}ValidPct", pct(v_["n_valid"] / v_["n_all"]), _fs); m(f"FA{nm}RReach", pct1(v_["R_reach"]), _fs)
    m(f"FA{nm}RDiff", pct1(v_["R_diff|reach"]), _fs); m(f"FA{nm}RJudge", pct(v_["R_judge|diff"]), _fs); m(f"FA{nm}HelpShare", pct(v_["helpful_share"]), _fs)
    m(f"FA{nm}NoDiffPct", pct(1 - v_["R_diff|reach"]), _fs)
    m(f"FA{nm}AbsInvalid", pct(1 - v_["n_valid"] / v_["n_all"]), _fs); m(f"FA{nm}AbsUnreached", pct((v_["n_valid"] - v_["n_reach"]) / v_["n_all"]), _fs)
    m(f"FA{nm}AbsReachNoDiff", pct((v_["n_reach"] - v_["n_reach_diff"]) / v_["n_all"]), _fs); m(f"FA{nm}AbsReachDiff", pct(v_["n_reach_diff"] / v_["n_all"]), _fs)
_agr = [tuple(map(int, _v[k_]["instrumented_output_agreement"].split("/"))) for k_ in ("Original", "S4")]
m("FAInstrAgree", f"{100 * min(a_ / b_ for a_, b_ in _agr):.1f}\\%", _fs)
for k_, kn in (("R_reach", "Reach"), ("R_diff|reach", "Diff"), ("valid_diff_task", "Task")):
    t_ = _v["S4_minus_Original_task_level"][k_]
    m(f"FAdelta{kn}", sg(t_["mean"]), _fs); m(f"FAdelta{kn}CI", f"[{sg(t_['ci95'][0])}, {sg(t_['ci95'][1])}]", _fs)
# unified cost and collection facts (consistency audit)
_a = json.load(open(_R / "consistency_audit.json")); _fs = "obligate_experiments/results/consistency_audit.json (m4/consistency_audit.py)"
co = _a["cost"]; n_ = co["n"]; op = co["obligate_per_task"]
tp_ = sum(v[0] for v in op.values()); tc_ = sum(v[1] for v in op.values())
kt = lambda x: f"{x / 1000:.0f}k" if x >= 1000 else f"{x:.0f}"
m("CostOGTotalPrompt", kt(tp_), _fs); m("CostOGTotalCompl", kt(tc_), _fs); m("CostOGUsd", f"\\${0.4e-6 * tp_ + 1.2e-6 * tc_:.3f}", _fs)
m("CostOGProbePrompt", kt(op["probe generation (2 sets, incl. retries)"][0]), _fs); m("CostOGLedgerPrompt", kt(op["requirement ledger"][0]), _fs)
m("CostOGReviewPrompt", kt(op["review J"][0]), _fs); m("CostOGCheckerPrompt", kt(op["checker (2 sets)"][0]), _fs)
tg_ = co["testgrad"]; mt = len(tg_)
m("CostTGN", mt, _fs); m("CostTGPrompt", kt(sum(x["p"] for x in tg_) / mt), _fs); m("CostTGCompl", kt(sum(x["c"] for x in tg_) / mt), _fs)
m("CostTGUsd", f"\\${sum(0.4e-6 * x['p'] + 1.2e-6 * x['c'] for x in tg_) / mt:.3f}", _fs)
m("CostTGWall", f"{st.mean(x['wall'] for x in tg_):.0f}", _fs); m("CostTGRuns", f"{st.mean(x['runs'] for x in tg_):.1f}", _fs)
vp_ = _a["Verified-fresh"]["probes"]
m("CostOGRuns", f"{sum(x + 1 for v in ('generic', 'diff') for x in vp_[v]['cands']) / n_:.0f}", _fs)
_c52 = json.load(open(_R / "cost_common52.json")); _fs2 = "obligate_experiments/results/cost_common52.json (cost_common52.py)"
_oc = _c52["common52"]
m("CostOGCN", _oc["n"], _fs2); m("CostOGCPrompt", kt(_oc["prompt"]), _fs2); m("CostOGCCompl", kt(_oc["completion"]), _fs2)
m("CostOGCUsd", f"\\${_oc['usd']:.3f}", _fs2); m("CostOGCRuns", f"{_oc['exec']:.0f}", _fs2); m("CostOGCProbePrompt", kt(_oc["gen_prompt"]), _fs2)
m("CostRatio", f"{_c52['ratio_usd_common52']:.1f}", _fs2)
_ro = json.load(open(_R / "repo_overlap_verified.json")); _fs3 = "obligate_experiments/results/repo_overlap_verified.json"
m("RepoSharedN", _ro["n_shared_repos"], _fs3); m("RepoFreshInShared", _ro["fresh_tasks_in_shared_repos"], _fs3)
m("RepoTaskOverlap", _ro["task_overlap"], _fs3); m("RepoMaxJacc", f"{_ro['max_issue_jaccard_dev_fresh'][0]:.2f}", _fs3)
for nm, key in (("Pro", "Pro"), ("Dswe", "DeepSWE"), ("Vfresh", "Verified-fresh")):
    d_ = _a[key]; m(f"Col{nm}Repos", d_["repos"], _fs); m(f"Col{nm}MaxRepo", d_["max_tasks_per_repo"], _fs)
_ct = (_R / "consistency_audit.txt").read_text()
for nm, key in (("Pro", "Pro"), ("Dswe", "DeepSWE"), ("Vfresh", "Verified-fresh")):
    blk = _ct.split(f"## {key}:")[1]
    mo = _re3.search(r"patch lines changed: correct median ([0-9.]+) .*?; incorrect median ([0-9.]+)", blk)
    m(f"Col{nm}LinesC", f"{float(mo[1]):.0f}", "consistency_audit.txt"); m(f"Col{nm}LinesW", f"{float(mo[2]):.0f}", "consistency_audit.txt")
m("ColNearDup", len(_a["near_duplicates"]), _fs)
_vd = json.load(open("/ARTIFACT/datasets/testgrad_setting/contested.json")); _fs = "testgrad_setting/contested.json + v3_dev/run_generic/candidates"
m("ColVdevRepos", len({t.split("__")[0] for t in _vd}), _fs)
m("ColVdevMaxRepo", max(Counter(t.split("__")[0] for t in _vd).values()), _fs)
def _lines(p_): return sum(1 for l in p_.splitlines() if (l.startswith("+") and not l.startswith("+++")) or (l.startswith("-") and not l.startswith("---")))
_pc = json.load(open(_R.parent.parent / "v3_dev/run_generic/candidates" / f"{_vd[0]}.json"))
_lc, _lw = [], []
for t in _vd:
    _pc = json.load(open(_R.parent.parent / "v3_dev/run_generic/candidates" / f"{t}.json"))
    _lc += [_lines(p_) for p_ in _pc["correct"]]; _lw += [_lines(p_) for p_ in _pc["incorrect"]]
m("ColVdevLinesC", f"{st.median(_lc):.0f}", _fs); m("ColVdevLinesW", f"{st.median(_lw):.0f}", _fs)
for nm, key in (("Pro", "Pro"), ("Dswe", "DeepSWE"), ("Vfresh", "Verified-fresh")):
    m(f"Col{nm}ProbesSet", f"{st.median(_a[key]['probes']['generic']['n_obs'] + _a[key]['probes']['diff']['n_obs']):g}", "consistency_audit.json")
# requirement ablation (25 Pro tasks)
_ra = (_R / "req_ablation.txt").read_text(); _fs = "obligate_experiments/results/req_ablation.txt"
m("ReqN", _re3.search(r"tasks (\d+)", _ra)[1], _fs)
for p_ in ("P1", "P2", "P3"):
    mo = _re3.search(rf"^{p_}: .*\| J ([0-9.]+)\s+E ([0-9.]+)\s+F\(E,J\) ([0-9.]+)", _ra, _re3.M)
    m(f"Req{p_.replace('1', 'One').replace('2', 'Two').replace('3', 'Three')}F", mo[3], _fs)
    m(f"Req{p_.replace('1', 'One').replace('2', 'Two').replace('3', 'Three')}J", mo[1], _fs)
for a_, b_ in (("P3", "P2"), ("P2", "P1"), ("P3", "P1")):
    mo = _re3.search(rf"{a_}-{b_} F\(E,J\)\s+([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", _ra)
    nm = f"Req{a_}{b_}".replace("1", "One").replace("2", "Two").replace("3", "Three")
    m(nm, sg(float(mo[1])), _fs); m(nm + "CI", f"[{sg(float(mo[2]))}, {sg(float(mo[3]))}]", _fs)

_tv = (_R.parent.parent / "m6_testgrad_pro/verified_result.txt").read_text(); _fs = "m6_testgrad_pro/verified_result.txt"
m("TGFidPass", _re3.search(r"^T\s+contested acc [0-9.]+\s+Pass@1 ([0-9.]+)", _tv, _re3.M)[1], _fs)
m("TGFidPaper", _re3.search(r"Paper ([0-9.]+)", _tv)[1], _fs)
# label-blind attribution, matched pool features, error structure (discussion)
_ab = (_R.parent / "reports/attribution_blind.md").read_text(); _fs = "obligate_experiments/reports/attribution_blind.md"
mo = _re3.search(r"kappa ([0-9.]+) \(label-shown design: ([0-9.]+)\)\. Agreed (\d+)/(\d+)", _ab)
m("AttrKappa", f"{float(mo[1]):.2f}", _fs); m("AttrKappaShown", f"{float(mo[2]):.2f}", _fs); m("AttrAgreed", mo[3], _fs); m("AttrN", mo[4], _fs)
mo = _re3.search(r"^\| All \| \d+ \| \d+ \| \d+ \((\d+)%\) \| \d+ \((\d+)%\)", _ab, _re3.M)
m("AttrConflictPct", f"{mo[1]}\\%", _fs); m("AttrInterpPct", f"{mo[2]}\\%", _fs)
_s2 = (_R / "stage2_ab.txt").read_text(); _fs = "obligate_experiments/results/stage2_ab.txt"
for k_, nm in (("DV", "Vdev"), ("DF", "Vfresh")):
    mo = _re3.search(rf"matched {k_} vs nearest Pro items: .*?difference ([+-][0-9.]+) \[([+-][0-9.]+), ([+-][0-9.]+)\]", _s2)
    m(f"Match{nm}", sg(float(mo[1])), _fs); m(f"Match{nm}CI", f"[{sg(float(mo[2]))}, {sg(float(mo[3]))}]", _fs)
_es = (_R / "error_structure.txt").read_text(); _fs = "obligate_experiments/results/error_structure.txt"
_rat = [float(x) for x in _re3.findall(r"N1 mean\s+[0-9.]+ ratio ([0-9.]+)", _es)]
m("ErrRatioLo", f"{min(_rat):.2f}", _fs); m("ErrRatioHi", f"{max(_rat):.2f}", _fs)

# case study (results/case_study.json, m4/case_study.py): django__django-14534, EFCS B1, fallback probe
_cs = json.load(open(_R / "case_study.json")); _fs = "obligate_experiments/results/case_study.json (m4/case_study.py)"
_c1 = next(x for x in _cs if x["arm"] == "B1" and x["probe"].endswith("02_id_fallback_when_missing"))
m("CaseNUnitsBOne", sum(x["arm"] == "B1" and x["task"] == _c1["task"] for x in _cs), _fs)
m("CaseNUnitsBTwo", sum(x["arm"] == "B2" and x["task"] == _c1["task"] for x in _cs), _fs)
m("CaseNCritBOne", sum(x["arm"] == "B1" and x["acc_before"] > x["acc_after"] for x in _cs), _fs)
_cc = [c for c in _c1["labels"] if _c1["labels"][c]]; _cw = [c for c in _c1["labels"] if not _c1["labels"][c]]
assert len(_cw) == 1 and sorted(_c1["rejected"]) == sorted(_cc)
_w = _cw[0]; _lead = _c1["leader_before"][0]
m("CaseNCorrect", len(_cc), _fs)
m("CaseJWrong", f"{_c1['J'][_w] / 100:.2f}", _fs); m("CaseJCorrectLo", f"{min(_c1['J'][c] for c in _cc) / 100:.2f}", _fs); m("CaseJCorrectHi", f"{max(_c1['J'][c] for c in _cc) / 100:.2f}", _fs)  # judge stores p_correct in percent
m("CaseECorrectBefore", f"{_c1['E_before'][_cc[0]]:d}".replace("-", "$-$"), _fs); m("CaseEWrongBefore", f"{_c1['E_before'][_w]:d}".replace("-", "$-$"), _fs)
m("CaseECorrectAfter", f"{_c1['E_after'][_cc[0]]:d}".replace("-", "$-$"), _fs)
assert len({_c1['E_before'][c] for c in _cc}) == 1 and len({_c1['E_after'][c] for c in _cc}) == 1
m("CaseFLeadBefore", f"{_c1['F_before'][_lead]:.2f}", _fs); m("CaseFWrongBefore", f"{_c1['F_before'][_w]:.2f}", _fs)
m("CaseFLeadAfter", f"{_c1['F_after'][_lead]:.2f}", _fs); m("CaseFWrongAfter", f"{_c1['F_after'][_w]:.2f}", _fs)
m("CaseOutCorrect", _c1["outputs"][_cc[0]].replace("RET ", ""), _fs); m("CaseOutWrong", _c1["outputs"][_w].replace("RET ", "").replace("_", "\\_"), _fs)
assert len({_c1["outputs"][c] for c in _cc}) == 1

macros["TableValidityRows"] = (OUT / "table_validity.tex").read_text().strip()
macros["TableCandidateRows"] = (OUT / "table_candidates.tex").read_text().strip()
prov["TableValidityRows"] = "repro_vs_gold.jsonl + runs/*/repro/{repro.json,repro_output.txt,repro_test.py}"
prov["TableCandidateRows"] = "bestk_report.json per_task"
# Phase 2A (group-level evidence; PLAN_phase2a.md)
_p2 = json.load(open(_R / "phase2a_a2a3a4a5.json")); _fs = "obligate_experiments/results/phase2a_a2a3a4a5.json"
_vb = max(_p2["a2"]["variants"].values(), key=lambda v: v["gain_pp"])
m("PtwoABestGain", f"{_vb['gain_pp']:+.1f}", _fs); m("PtwoANVar", sum(1 for k in _p2["a2"]["variants"] if not k.startswith("none")), _fs)
m("PtwoARefRule", _p2["a2"]["ref_rule"], _fs)
# Cross-method replication on TestGRAD evidence and ranking reversal (PLAN_crossmethod.md)
_x2 = json.load(open(_R / "crossmethod.json")); _fs = "obligate_experiments/results/crossmethod.json"
_TGN = {"Pro": "Pro", "Verified dev": "Vdev", "Verified fresh": "Vfresh"}
for _n, _k in _TGN.items():
    _a = _x2["A"][_n]["TG"]
    m(f"TGDelta{_k}", f"{100 * _a['delta_vs_J']['R3'][0]:+.1f}".replace("-", "$-$"), _fs)
    m(f"TGSep{_k}", pct(_a["mean"]["has_sep"]), _fs)
_ap = _x2["A"]["Pro"]["TG"]; _d = _ap["delta_vs_J"]["R1"]
m("TGNativeVsJPro", f"{100 * _d[0]:+.1f}".replace("-", "$-$"), _fs); m("TGNativeVsJProCI", f"[{100 * _d[1]:+.1f}, {100 * _d[2]:+.1f}]".replace("-", "$-$"), _fs)
_it = _x2["A5"]["Pro"]["iterations"]
m("TGCovStart", pct(_it[0][1]), _fs); m("TGCovEnd", pct(_it[-1][1]), _fs)
m("TGAccStart", f3(_it[0][2]), _fs); m("TGAccEnd", f3(_it[-1][2]), _fs)
_lf = [_x2["A"][_n]["TG"]["decomp"]["R3|false"]["p_leader_correct"] for _n in _TGN]
m("TGLeaderFalseLo", f"{min(_lf):.2f}", _fs); m("TGLeaderFalseHi", f"{max(_lf):.2f}", _fs)
m("TGRedundVdev", pct(_x2["A"]["Verified dev"]["TG"]["decomp"]["R3|correct"]["nochange_share"]), _fs)
_jh = [_x2["A"][_n]["TG"]["mean"]["G4x"] - _x2["A"][_n]["TG"]["mean"][_x2["A"][_n]["TG"]["B*"]] for _n in _TGN]
m("TGJointLo", f"{100 * min(_jh):.0f}", _fs); m("TGJointHi", f"{100 * max(_jh):.0f}", _fs)
_g = _x2["A"]["Pro"]["TG"]["mean"]; m("TGGtwoxBstarPro", f"{100 * (_g['G2x'] - _g[_x2['A']['Pro']['TG']['B*']]):+.1f}", _fs)
m("CompTauOneThree", f"{_x2['B']['tau_b']['1-3']:.2f}", _fs); m("CompNSel", len(_x2["B"]["acc"]["1"]), _fs)
m("CompRobustRev", _x2["B"]["counts"]["robust"], _fs)
m("CompCVRegretMax", f"{100 * max(v[0] for v in _x2['B']['regret_cv'].values()):.1f}", _fs)
_ch = json.load(open(_R / "chance_helpful.json")); _fs = "obligate_experiments/results/chance_helpful.json"
for _n, _k in (("Pro", "Pro"), ("Verified dev", "Vdev"), ("Verified fresh", "Vfresh"), ("DeepSWE", "Dswe")):
    _e = _ch[_n]["excess"]["part"]
    m(f"Chance{_k}Excess", f"{100 * _e[0]:+.1f}".replace("-", "$-$"), _fs)
    m(f"Chance{_k}ExcessCI", f"[{100 * _e[1]:+.1f}, {100 * _e[2]:+.1f}]".replace("-", "$-$"), _fs)
for _n, _k in (("Pro", "Pro"), ("Verified dev", "Vdev"), ("Verified fresh", "Vfresh")):
    m(f"TGDelta{_k}Hi", f"{100 * _x2['A'][_n]['TG']['delta_vs_J']['R3'][2]:+.1f}".replace("-", "$-$"), "obligate_experiments/results/crossmethod.json")
# v5.8 offline analyses (PLAN_v58_offline.md)
_v8 = json.load(open(_R / "v58_offline.json")); _fs = "obligate_experiments/results/v58_offline.json"
_pp = lambda x: f"{100 * x:+.1f}".replace("-", "$-$")
_ppci = lambda v: f"[{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]".replace("-", "$-$")
_o1 = _v8["O1"]["effects"]
for _key, _mac in (("checker P2-P1", "OneChkTwoOne"), ("checker P3-P1", "OneChkThreeOne"), ("checker P3-P2", "OneChkThreeTwo"),
                   ("review P2-P1", "OneRevTwoOne"), ("review P3-P1", "OneRevThreeOne"), ("review P3-P2", "OneRevThreeTwo")):
    m(f"O{_mac}", _pp(_o1[_key][0]), _fs); m(f"O{_mac}CI", _ppci(_o1[_key]), _fs)
_o1s = _v8["O1"].get("checker", {})
_o2 = _v8["O2"]
for _n, _k in (("Pro", "Pro"), ("Verified dev", "Vdev"), ("Verified fresh", "Vfresh"), ("DeepSWE", "Dswe")):
    for _src in ("OG", "TG"):
        _r = _o2.get(f"{_src}|{_n}")
        if _r:
            m(f"OTwo{_src}{_k}Obs", _pp(_r["observed"][0]), _fs)
            m(f"OTwo{_src}{_k}Ex", _pp(_r["excess_part"][0]), _fs); m(f"OTwo{_src}{_k}ExCI", _ppci(_r["excess_part"]), _fs)
_o3 = _v8["O3"]
for _n, _k in (("Pro", "Pro"), ("Verified dev", "Vdev"), ("Verified fresh", "Vfresh")):
    for _kk, _w in ((1, "One"), (2, "Two"), (3, "Three")):
        _c = _o3[f"{_n}|{_kk}"]
        m(f"OThree{_k}{_w}Rand", f"{_c['q_random']:.2f}", _fs); m(f"OThree{_k}{_w}Lead", f"{_c['q_leader']:.2f}", _fs)
        m(f"OThree{_k}{_w}B", f"{100 * _c['B_random']:.1f}", _fs); m(f"OThree{_k}{_w}H", f"{100 * _c['H_random']:.1f}", _fs)
_o4 = _v8["O4"]; _rf = [_o4[_n]["rho_fusion_minus_J"][0] for _n in _o4]
m("OFourLo", f"{min(_rf):+.2f}", _fs); m("OFourHi", f"{max(_rf):+.2f}", _fs)
# Verified fresh: frozen selector on the tasks TestGRAD completed (H2, paired)
_t = (_R.parent.parent / "v3_frozen/pooled68_result_v2.txt").read_text(); _fs = "v3_frozen/pooled68_result_v2.txt"
_mm = _re3.search(r"F\(E_union,J\) on same: ([\d.]+), Random ([\d.]+)", _t); m("VfreshFEuCommon", _mm.group(1), _fs); m("VfreshRandCommon", _mm.group(2), _fs)
_mm = _re3.search(r"H2: F\(E_union,J\) - TestGRAD: ([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\]", _t)
m("VfreshHTwoDiff", _mm.group(1).replace("-", "$-$"), _fs); m("VfreshHTwoDiffCI", f"[{_mm.group(2)}, {_mm.group(3)}]".replace("-", "$-$"), _fs)
# Oracle headroom over the best fixed rule (both evidence sources, same B* definition)
_su = json.load(open(_R / "utility_phase1_supp.json")); _fs = "obligate_experiments/results/utility_phase1_supp.json; crossmethod.json"
_orow = {"G2x": [], "G4x": [], "TGG2x": [], "TGG4x": []}
for _n in ("Pro", "Verified dev", "Verified fresh", "DeepSWE"):
    _h = _su[_n]["headroom"]; _orow["G2x"].append(f"{_h['Competitive G2x-B*']['pp']:+.1f}"); _orow["G4x"].append(f"{_h['Joint G4x-B*']['pp']:+.1f}")
    if _n in _x2["A"]:
        _a = _x2["A"][_n]["TG"]; _b = _a["mean"][_a["B*"]]
        _orow["TGG2x"].append(f"{100 * (_a['mean']['G2x'] - _b):+.1f}"); _orow["TGG4x"].append(f"{100 * (_a['mean']['G4x'] - _b):+.1f}")
    else:
        _orow["TGG2x"].append("--"); _orow["TGG4x"].append("--")
_fx = lambda l: " & ".join(x.replace("-", "$-$") if x != "--" else x for x in l)
m("TableOracleRows", "\\ov{} probes & evidence selection & " + _fx(_orow["G2x"]) + " \\\\\n & joint & " + _fx(_orow["G4x"]) +
  " \\\\\nTestGRAD tests & evidence selection & " + _fx(_orow["TGG2x"]) + " \\\\\n & joint & " + _fx(_orow["TGG4x"]) + " \\\\", _fs)
# v5.8b offline analyses (PLAN_v58b_offline.md)
_v9 = json.load(open(_R / "v58b_offline.json")); _fs = "obligate_experiments/results/v58b_offline.json"
for _n, _k in (("Pro", "Pro"), ("Verified dev", "Vdev"), ("Verified fresh", "Vfresh"), ("DeepSWE", "Dswe")):
    _o = _v9["O6"][_n]
    m(f"OSixHelp{_k}", _pp(_o["helpful"][0]), _fs); m(f"OSixHelp{_k}CI", _ppci([None] + _o["helpful"][:0] + [_o["helpful"][1], _o["helpful"][2]]) if False else f"[{100 * _o['helpful'][1]:+.1f}, {100 * _o['helpful'][2]:+.1f}]".replace("-", "$-$"), _fs)
    m(f"OSixUtil{_k}", _pp(_o["utility"][0]), _fs)
    _s = _v9["O5"][f"OG|{_n}"]["S2-S0"]["excess_diff"]; m(f"OFiveLoo{_k}", _pp(_s[0]), _fs); m(f"OFiveLoo{_k}CI", _ppci(_s), _fs)
_st = _v9["O6"]["Verified dev"]["strata"]
m("OSixVdevGood", _pp(_st["J_above_random"][1]), _fs); m("OSixVdevBad", _pp(_st["J_not_above"][1]), _fs)
m("OSixVdevDiff", _pp(_st["diff"][0]), _fs); m("OSixVdevDiffCI", _ppci(_st["diff"]), _fs)
_l = [_v9["O5"][f"TG|{_n}"]["S2-S0"]["excess_diff"][0] for _n in ("Pro", "Verified dev", "Verified fresh")]
m("OFiveTGLo", _pp(min(_l)), _fs); m("OFiveTGHi", _pp(max(_l)), _fs)
for _n, _k in (("Pro", "Pro"), ("Verified dev", "Vdev"), ("Verified fresh", "Vfresh")):
    for _kk, _w in ((1, "One"), (2, "Two"), (3, "Three")):
        for _pl, _P in (("random", "Rand"), ("leader", "Lead")):
            _r = _v9["O7"][f"{_n}|{_kk}|{_pl}"]["roots"]
            m(f"OSeven{_k}{_w}{_P}", f"{_r[0]:.2f}" if len(_r) == 1 else ("none" if not _r else "/".join(f"{x:.2f}" for x in _r)), _fs)
# Cross-model component swap (PLAN_xmodel.md)
_xm = json.load(open(_R / "xmodel.json")); _fs = "obligate_experiments/results/xmodel.json"
_ch = [(_xm[n]["checker"]["accepted_set_changed"], _xm[n]["checker"]["probes"]) for n in ("Pro", "Verified fresh")]
m("XMChangedLo", pct(min(a / b for a, b in _ch)), _fs); m("XMChangedHi", pct(max(a / b for a, b in _ch)), _fs)
m("XMHelpPro", _pp(_xm["Pro"]["checker"]["glm_minus_qwen"][0]), _fs); m("XMHelpVfresh", _pp(_xm["Verified fresh"]["checker"]["glm_minus_qwen"][0]), _fs)
m("XMJPro", _pp(_xm["Pro"]["diff"]["J: M2-M0"][0]), _fs); m("XMJVfresh", _pp(_xm["Verified fresh"]["diff"]["J: M2-M0"][0]), _fs)
m("XMN", len(_xm["Pro"]["tasks"]) + len(_xm["Verified fresh"]["tasks"]), _fs)
# v6 Phase A/B (PLAN_v6_phaseA.md): component-action oracle and label-free allocation, NO-GO
_v6 = json.load(open(_R / "v6_phaseA.json")); _fs = "obligate_experiments/results/v6_phaseA.json (m4/v6_phaseA.py)"
m("VSixExcess", _pp(_v6["gateA_excess_dev"]), _fs)
_sl = [_v6["phaseA"][n]["share_stop_lossless"] for n in ("Pro", "Verified dev")]
m("VSixLossLo", f"{100 * min(_sl):.0f}\\%", _fs); m("VSixLossHi", f"{100 * max(_sl):.0f}\\%", _fs)
(OUT / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()))
(OUT / "provenance.json").write_text(json.dumps(prov, indent=2))
print(json.dumps(macros, indent=1))
