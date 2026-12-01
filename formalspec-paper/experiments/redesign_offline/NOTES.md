# Offline re-aggregation for the redesign (2026-11-06; diagnosis only, all tasks previously used)

Code: `leakfree_v2/m4/redesign_offline.py`; output `result.txt`. No LLM, no Docker.

Stage 2 (prior results, read again):
- Blind requirement oracle (Stage B, Pro dev): precision 0.799 vs checker 0.758, but half the recall; lower ranking.
- Task-level contract + blind compile (m4_contract, Pro dev): Gate D failed (precision 0.698 vs 0.758).
- Probe filters S/O/R (m4_probefilter, Pro dev): Gate E failed; removed rejections were as precise as kept ones.
- Group review G0/G1 (m4_groupreview, Pro dev, Qwen): comparing patches did not help (G0 0.596 vs J 0.622 AUC);
  adding raw probe outputs helped G1 over G0 but did not beat F(E,J).
- Consensus (m4_consensus, Pro test 80): NO GO; group consensus at chance in 1-correct subsets.
- Data: all 116 eligible Pro tasks in the 3 repositories (34 dev + 82 test) are used. SWEPatchTest has ~500 unused
  tasks with both labels (33 DeepSWE Python, 7 Pro Python, 219 Pro Go/JS/TS), not checked.

Stage 1 (this run): see result.txt. Summary in the conversation of 2026-11-06.
