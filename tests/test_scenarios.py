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

    def test_markdown_comments_do_not_create_scenarios_or_change_context(self):
        source = "<!--\r\n## Context\r\n" + CASE.replace("\n", "\r\n") + "-->\r\n"
        visible = CASE.replace("\n", "\r\n")
        self.path.write_bytes((source + visible).encode())
        plan = draft(self.path)
        self.assertEqual(len(plan["scenarios"]), 1)
        self.assertEqual(plan["scenarios"][0]["source"]["start_line"], 7)
        self.assertEqual(plan["scenarios"][0]["source"]["quote"], visible)
        self.assertEqual(plan["unresolved"], [])

    def test_literal_comment_markers_in_code_and_assertions_are_preserved(self):
        case = CASE.replace("1.2.0", "<!-- literal -->")
        self.path.write_text("Display `<!--` literally.\n" + case, encoding="utf-8")
        plan = draft(self.path)
        self.assertEqual(plan["scenarios"][0]["assertions"][0]["expected"], "<!-- literal -->")
        self.assertEqual(len(plan["unresolved"]), 1)

    def test_physical_lines_preserve_endings_and_embedded_unicode_separator(self):
        for ending in ("\n", "\r\n", "\r"):
            with self.subTest(ending=ending):
                quote = CASE.replace("\n", ending)
                prose = "Prose with an embedded \u2028 separator" + ending
                self.path.write_bytes((prose + quote).encode())
                plan = draft(self.path)
                self.assertEqual(plan["scenarios"][0]["source"], {
                    "start_line": 2, "end_line": 4, "quote": quote,
                })
                self.assertEqual(plan["unresolved"][0]["source"]["quote"], prose)

    def test_reviewed_input_cannot_alter_requirement_assertions(self):
        plan = draft(self.path)
        plan["execution"] = {
            "launch": {"kind": "script", "name": "app.py"},
            "scenarios": {"version": {"stdin": "read me", "fixtures": {"input.txt": "fixture"}}},
        }
        self.assertEqual(validate(self.path, plan), plan)
        altered = copy.deepcopy(plan)
        altered["scenarios"][0]["assertions"][0]["expected"] = "changed"
        with self.assertRaisesRegex(ValueError, "differs"):
            validate(self.path, altered)
        for path in ("../escape.txt", "app.py"):
            with self.subTest(path=path):
                altered = copy.deepcopy(plan)
                altered["execution"]["scenarios"]["version"]["fixtures"][path] = "invalid"
                with self.assertRaises(ValueError):
                    validate(self.path, altered)
