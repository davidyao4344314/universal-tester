import copy
import tempfile
import unittest
from pathlib import Path

from universal_tester.scenarios import draft, validate

CASE = (
    "```universal-tester-case\n"
    '{"id":"version","args":["--version"],"assertions":'
    '[{"select":"stdout","op":"contains","expected":"1.2.0"}]}\n'
    "```\n"
)


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(folder) / "requirements.md"
        self.path.write_bytes(("# Requirements\n" + CASE + "Support fast start.\n").encode())

    def test_citations_and_unresolved_prose(self):
        plan = draft(self.path)
        self.assertEqual(plan["scenarios"][0]["source"]["quote"], CASE)
        self.assertEqual(plan["scenarios"][0]["source"]["start_line"], 2)
        self.assertEqual(plan["unresolved"][0]["source"]["quote"], "Support fast start.\n")
        self.assertEqual(validate(self.path, plan), plan)

    def test_changed_contract_and_requirements_are_rejected(self):
        plan = draft(self.path)
        altered = copy.deepcopy(plan)
        altered["scenarios"][0]["assertions"][0]["expected"] = "different"
        with self.assertRaisesRegex(ValueError, "differs"):
            validate(self.path, altered)
        self.path.write_text(CASE, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "revision"):
            validate(self.path, plan)

    def test_blocks_in_context_and_nested_fences_do_not_become_cases(self):
        self.path.write_text("## Context\n" + CASE + "## Criteria\n~~~md\n" + CASE + "~~~\n")
        plan = draft(self.path)
        self.assertFalse(plan["scenarios"])
        self.assertEqual(len(plan["unresolved"]), 1)
