"""ObliGate-D: select a small requirement-test portfolio that separates patches.

The selector never reads official verdicts.  It consumes requirement/test provenance
and candidate execution outcomes, then greedily trades off obligation coverage,
candidate disagreement, mutation evidence, stability, and redundancy.  Labels are
used only by the optional evaluation layer outside this module.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path


PASS = "PASS"
VALID = {"PASS", "ASSERTION_FAIL"}


def _entropy(values: list[bool]) -> float:
    if not values or len(set(values)) == 1:
        return 0.0
    p = sum(values) / len(values)
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def _jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a or b else 1.0


def build_test_profiles(candidates: list[dict], repro: dict, mutation_scores: dict[str, float] | None = None,
                        stability_scores: dict[str, float] | None = None) -> tuple[list[dict], list[str]]:
    """Construct label-free test profiles from structured candidate runner records.

    Candidates with an abstaining suite are excluded from the disagreement calculation;
    their presence remains visible in ``excluded_candidates`` rather than being counted
    as a failed patch.
    """
    mutation_scores, stability_scores = mutation_scores or {}, stability_scores or {}
    obligation_of = repro.get("test_obligations", {})
    all_nodes = list(repro.get("fail_on_base", []))
    by_node: dict[str, list[tuple[str, str]]] = defaultdict(list)
    excluded: list[str] = []
    for cand in candidates:
        cid = str(cand.get("candidate_id", cand.get("sample", len(excluded))))
        suite = cand.get("suite_status", "OK")
        node_map = cand.get("nodes", cand.get("obligation_results", {}))
        if suite != "OK":
            excluded.append(cid)
            continue
        for node in all_nodes:
            value = node_map.get(node, {})
            status = value.get("status") if isinstance(value, dict) else value
            if status not in VALID:
                excluded.append(cid)
                break
            by_node[node].append((cid, status))
    # A candidate with one bad node must not partially affect other tests.
    excluded_set = set(excluded)
    profiles = []
    for node in all_nodes:
        outcomes = [(cid, status) for cid, status in by_node[node] if cid not in excluded_set]
        if not outcomes:
            continue
        passed = {cid for cid, status in outcomes if status == PASS}
        signatures = [status == PASS for _, status in outcomes]
        profiles.append({
            "node": node,
            # pytest parameterization appends ``[case]`` to the node ID while
            # generation-time AST provenance is stored at function granularity.
            "obligation": obligation_of.get(node) or obligation_of.get(node.split("[", 1)[0]),
            "pass_candidates": passed,
            "candidate_count": len(outcomes),
            "disagreement": _entropy(signatures),  # [0, 1] for binary test outcomes
            "mutation_score": float(mutation_scores.get(node, 0.0)),
            "stability": float(stability_scores.get(node, 1.0)),
        })
    return profiles, sorted(excluded_set)


def select_portfolio(profiles: list[dict], max_tests: int = 8) -> list[dict]:
    """Greedily choose a diverse portfolio; no outcome labels enter this function."""
    remaining = list(profiles)
    selected: list[dict] = []
    seen_obligations: set[str] = set()
    while remaining and len(selected) < max_tests:
        def utility(t: dict) -> float:
            coverage = 1.0 if t.get("obligation") and t["obligation"] not in seen_obligations else 0.0
            redundancy = max((_jaccard(t["pass_candidates"], s["pass_candidates"]) for s in selected), default=0.0)
            # Mutation evidence is optional in a first run; its absence is not treated as evidence of quality.
            mutation = t["mutation_score"] if t["mutation_score"] > 0 else 0.5
            return (0.45 * t["disagreement"] + 0.25 * coverage + 0.20 * mutation +
                    0.10 * t["stability"] - 0.25 * redundancy)
        choice = max(remaining, key=lambda t: (utility(t), t["node"]))
        choice = dict(choice, utility=round(utility(choice), 6))
        selected.append(choice)
        if choice.get("obligation"):
            seen_obligations.add(choice["obligation"])
        remaining = [t for t in remaining if t["node"] != choice["node"]]
    return selected


def rank_candidates(candidates: list[dict], portfolio: list[dict]) -> list[dict]:
    """Reliability-weighted pass score; abstentions are reported, never assigned zero."""
    weights = {t["node"]: 0.55 + 0.25 * t["disagreement"] + 0.10 * max(t["mutation_score"], 0.0) +
               0.10 * t["stability"] for t in portfolio}
    ranked = []
    for cand in candidates:
        cid = str(cand.get("candidate_id", cand.get("sample", "unknown")))
        node_map = cand.get("nodes", cand.get("obligation_results", {}))
        if cand.get("suite_status", "OK") != "OK" or any(
                (node_map.get(node, {}).get("status") if isinstance(node_map.get(node, {}), dict) else node_map.get(node)) not in VALID
                for node in weights):
            ranked.append({"candidate_id": cid, "status": "ABSTAIN", "score": None})
            continue
        passed_weight = sum(weight for node, weight in weights.items()
                            if (node_map[node].get("status") if isinstance(node_map[node], dict) else node_map[node]) == PASS)
        ranked.append({"candidate_id": cid, "status": "SCORED", "score": round(passed_weight / sum(weights.values(), 1.0), 6)})
    return sorted(ranked, key=lambda r: (r["score"] is not None, r["score"] or -1), reverse=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Build and score an ObliGate-D test portfolio without correctness labels.")
    ap.add_argument("repro_json", type=Path)
    ap.add_argument("candidate_jsonl", type=Path, help="structured_runner records, one candidate per line")
    ap.add_argument("--mutation-scores", type=Path, help="optional JSON object: node ID -> kill rate")
    ap.add_argument("--stability-scores", type=Path, help="optional JSON object: node ID -> repeat pass consistency")
    ap.add_argument("--max-tests", type=int, default=8)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    repro = json.loads(args.repro_json.read_text())
    candidates = [json.loads(line) for line in args.candidate_jsonl.read_text().splitlines() if line.strip()]
    mutations = json.loads(args.mutation_scores.read_text()) if args.mutation_scores else {}
    stability = json.loads(args.stability_scores.read_text()) if args.stability_scores else {}
    profiles, excluded = build_test_profiles(candidates, repro, mutations, stability)
    portfolio = select_portfolio(profiles, args.max_tests)
    args.out.write_text(json.dumps({"method": "ObliGate-D", "portfolio": portfolio,
                                    "excluded_candidates": excluded,
                                    "ranking": rank_candidates(candidates, portfolio)}, indent=2, default=sorted))


if __name__ == "__main__":
    main()
