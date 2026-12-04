import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from metrics import matched_random, summarize, validate
from reproduce import load_data, project


class MetricsTests(unittest.TestCase):
    def rows(self):
        pairs = [("wrong", "correct", True), ("correct", "wrong", True),
                 ("nonanswer", "correct", True), ("correct", "correct", None),
                 ("wrong", "wrong", False)]
        return [{"id": f"fixture-{i}", "luna": {"state": a, "format_valid": a != "nonanswer"},
                 "sol": {"state": b, "format_valid": True},
                 "routes": dict.fromkeys(("rule1", "narrow", "broad", "self_request"), flag),
                 "costs_nano": {"luna": 2, "sol": 10, "contract": 3, "verifier": 4, "self": 1}}
                for i, (a, b, flag) in enumerate(pairs)]

    def test_rescue_is_not_detection_or_delivery(self):
        result = summarize(self.rows(), "narrow")
        self.assertEqual(result["outcomes"], {"correct": 2, "wrong": 2, "malformed": 0, "nonanswer": 0, "unknown": 1})
        self.assertEqual((result["wrong_rescues"], result["delivery_rescues"], result["regressions"], result["correct_to_unknown"]), (1, 1, 1, 1))
        self.assertEqual(result["format_valid"]["wrong_caught"], 1)
        self.assertEqual(result["format_valid"]["precision"], .5)

    def test_unknown_routes_and_costs_never_become_zero(self):
        result = summarize(self.rows(), "narrow")
        self.assertIsNone(result["cost"]["attributed_total_nano"])
        self.assertEqual(result["cost"]["unknown_cost_rows"], 1)
        self.assertEqual(result["cost"]["identified_row_cost_nano"], 66)
        self.assertEqual(sum(result["cost"]["components_identified_rows_nano"].values()), 66)

    def test_standalone_sol_excludes_checkers(self):
        self.assertEqual(summarize(self.rows(), "sol")["cost"]["attributed_total_nano"], 50)
        rows = self.rows()
        rows[3]["routes"]["self_request"] = False
        self.assertEqual(summarize(rows, "self_request")["cost"]["attributed_total_nano"], 45)

    def test_escalation_never_chooses_by_correctness(self):
        row = self.rows()[1]
        self.assertEqual(summarize([row], "narrow")["outcomes"]["wrong"], 1)

    def test_random_keeps_mandatory_flags_and_does_not_filter_unknown_grades(self):
        rows = self.rows()
        rows[2]["routes"]["rule1"] = False
        rows[2]["luna"]["state"] = "unknown"
        a = matched_random(rows, "narrow", draws=100, seed=7)
        b = matched_random(rows, "narrow", draws=100, seed=7)
        self.assertEqual(a, b)
        self.assertEqual(a["eligible"], 4)
        self.assertEqual(a["selection_counts"]["fixture-0"], 100)
        self.assertEqual(a["selection_counts"]["fixture-1"], 100)
        self.assertGreater(a["selection_counts"]["fixture-2"], 0)
        self.assertEqual(a["selection_counts"]["fixture-3"], 0)
        self.assertEqual(sum(a["selection_counts"].values()), 300)

    def test_partial_target_mask_blocks_count_matching(self):
        rows = self.rows()
        rows[4]["routes"]["narrow"] = None
        self.assertEqual(matched_random(rows, "narrow", 10)["status"], "unidentified_target_count")

    def test_invalid_cost_and_non_nested_rules_rejected(self):
        for amount in (-1, True, 1.2):
            rows = self.rows(); rows[0]["costs_nano"]["luna"] = amount
            with self.assertRaises(ValueError): validate(rows)
        rows = self.rows(); rows[0]["routes"]["broad"] = False
        with self.assertRaises(ValueError): validate(rows)


class AcceptedDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, _ = load_data(Path(__file__).resolve().parents[1] / "data/observations.json")

    def test_full_frames_and_main_cohorts(self):
        expected = {"dsbench": (132, 128), "databench": (90, 87), "hitab": (50, 50)}
        for name, (assigned, complete) in expected.items():
            rows = self.data["datasets"][name]["rows"]
            self.assertEqual(len(rows), assigned)
            self.assertEqual(sum(r["operational_complete"] for r in rows), complete)
        self.assertEqual(sum(r["source_qualified"] for r in self.data["datasets"]["hitab"]["rows"]), 41)

    def test_accepted_main_comparison_counts(self):
        expected = {"dsbench": [59, 88, 100, 100, 97, 100],
                    "databench": [77, 78, 79, 79, 78, 80],
                    "hitab": [30, 30, 34, 34, 32, 34]}
        policies = ("luna", "rule1", "narrow", "broad", "self_request", "sol")
        for name, correct in expected.items():
            dataset = self.data["datasets"][name]
            rows = [r for r, source in zip(project(dataset, dataset["primary_regime"]), dataset["rows"]) if source["operational_complete"]]
            self.assertEqual([summarize(rows, p)["outcomes"]["correct"] for p in policies], correct)

    def test_hitab_unresolved_remain_unknown_but_costed(self):
        dataset = self.data["datasets"]["hitab"]
        result = summarize(project(dataset, "source_key"), "narrow")
        self.assertEqual(result["outcomes"]["unknown"], 9)
        self.assertEqual(result["escalated"], 18)
        self.assertEqual(result["cost"]["attributed_total_nano"], 626541500)
        self.assertEqual(result["unknown_flagged"], 7)

    def test_databench_strict_unknowns_are_not_native_wrong(self):
        dataset = self.data["datasets"]["databench"]
        strict = summarize(project(dataset, "strict"), "narrow")
        native = summarize(project(dataset, "native"), "narrow")
        self.assertEqual(strict["outcomes"]["unknown"], 5)
        self.assertEqual(native["outcomes"]["unknown"], 3)


if __name__ == "__main__": unittest.main()
