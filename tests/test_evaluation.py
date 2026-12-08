import unittest

from universal_tester.evaluation import Capture, Observation, evaluate


def plan(operator="contains", unresolved=False):
    return {
        "scenarios": [{
            "id": "version", "source": {"start_line": 1, "end_line": 3},
            "assertions": [{"select": "stdout", "op": operator, "expected": "1.2.0"}],
        }],
        "unresolved": [{"reason": "Ambiguous"}] if unresolved else [],
    }


class EvaluationTests(unittest.TestCase):
    def test_truncated_positive_containment_is_decisive(self):
        observed = [Observation("version", stdout=Capture("v1.2.0", "stdout", complete=False))]
        result = evaluate(plan(), observed)
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(result["findings"][0]["evidence_id"], "stdout")
        self.assertEqual(evaluate(plan("equals"), observed)["verdict"], "INCOMPLETE")

    def test_negative_containment_needs_complete_output(self):
        partial = Observation("version", stdout=Capture("other", "stdout", complete=False))
        self.assertEqual(evaluate(plan(), [partial])["verdict"], "INCOMPLETE")
        full = Observation("version", stdout=Capture("other", "stdout"))
        result = evaluate(plan(unresolved=True), [full])
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["counts"], {"PASS": 0, "FAIL": 1, "INCOMPLETE": 1})

    def test_missing_evidence_never_passes(self):
        self.assertEqual(evaluate(plan(), [])["verdict"], "INCOMPLETE")
        self.assertEqual(evaluate({"scenarios": [], "unresolved": []}, [])["verdict"], "INCOMPLETE")
        observed = Observation("version", stdout=Capture("1.2.0", ""))
        self.assertEqual(evaluate(plan(), [observed])["verdict"], "INCOMPLETE")
