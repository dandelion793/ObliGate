"""Small deterministic checks for ObliGate-D's label-free selection semantics."""
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from obligate_d import build_test_profiles, rank_candidates, select_portfolio


class ObliGateDTests(unittest.TestCase):
    def setUp(self):
        self.repro = {
            "fail_on_base": ["t.py::test_a", "t.py::test_b", "t.py::test_c"],
            "test_obligations": {"t.py::test_a": "O01", "t.py::test_b": "O02", "t.py::test_c": "O01"},
        }
        self.candidates = [
            {"candidate_id": "a", "suite_status": "OK", "nodes": {
                "t.py::test_a": {"status": "PASS"}, "t.py::test_b": {"status": "ASSERTION_FAIL"},
                "t.py::test_c": {"status": "PASS"}}},
            {"candidate_id": "b", "suite_status": "OK", "nodes": {
                "t.py::test_a": {"status": "ASSERTION_FAIL"}, "t.py::test_b": {"status": "PASS"},
                "t.py::test_c": {"status": "ASSERTION_FAIL"}}},
            {"candidate_id": "broken", "suite_status": "ABSTAIN", "nodes": {}},
        ]

    def test_abstentions_do_not_become_failures(self):
        profiles, excluded = build_test_profiles(self.candidates, self.repro)
        self.assertEqual(excluded, ["broken"])
        self.assertEqual({p["candidate_count"] for p in profiles}, {2})

    def test_portfolio_prefers_diversity_and_ranking_preserves_abstention(self):
        profiles, _ = build_test_profiles(self.candidates, self.repro, {"t.py::test_b": 1.0})
        portfolio = select_portfolio(profiles, max_tests=2)
        self.assertEqual(len(portfolio), 2)
        ranking = rank_candidates(self.candidates, portfolio)
        self.assertEqual(ranking[-1]["candidate_id"], "broken")
        self.assertEqual(ranking[-1]["status"], "ABSTAIN")


if __name__ == "__main__":
    unittest.main()
