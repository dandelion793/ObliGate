"""Addendum to the consistency audit (zero LLM cost): overlap between Verified dev (92) and Verified fresh (68), which the
original audit did not compare. Usage (from leakfree_v2): VERIFIED=1 python3 <this file> -> results/repo_overlap_verified.json
"""
import json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/ARTIFACT/formalspec-agentbench/leakfree_v2"); sys.path.insert(0, "/ARTIFACT/formalspec-agentbench/leakfree_v2/m4")
import verified_task
from v3_eval import CONTESTED, X
dev = list(CONTESTED); fresh = json.load(open(X / "v3_frozen/fresh_tasks.json"))
L = {t: verified_task.load_task(t) for t in dev + fresh}
rd = Counter(L[t]["repo"] for t in dev); rf = Counter(L[t]["repo"] for t in fresh); sh = sorted(set(rd) & set(rf))
tok = lambda s: set(re.findall(r"\w+", s.lower()))
td = {t: tok(L[t]["problem_statement"]) for t in dev}; tf = {t: tok(L[t]["problem_statement"]) for t in fresh}
mj = max((len(a & b) / len(a | b), x, y) for x, a in td.items() for y, b in tf.items())
out = {"n_dev": len(dev), "n_fresh": len(fresh), "task_overlap": len(set(dev) & set(fresh)), "repos_dev": dict(rd), "repos_fresh": dict(rf),
       "shared_repos": sh, "n_shared_repos": len(sh), "fresh_tasks_in_shared_repos": sum(rf[r] for r in sh),
       "dev_tasks_in_shared_repos": sum(rd[r] for r in sh), "max_issue_jaccard_dev_fresh": mj}
print(json.dumps(out, indent=1))
(X / "obligate_experiments/results/repo_overlap_verified.json").write_text(json.dumps(out, indent=1) + "\n")
