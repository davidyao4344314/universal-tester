import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from universal_tester import __version__


class CliSmokeTests(unittest.TestCase):
    def invoke(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "universal_tester", *args],
            capture_output=True,
            text=True,
            timeout=5,
        )

    def test_help_lists_available_commands(self) -> None:
        result = self.invoke("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("plan", "inspect", "verify"):
            self.assertIn(command, result.stdout)

    def test_version(self) -> None:
        result = self.invoke("--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), f"universal-tester {__version__}")

    def test_plan_writes_a_draft_without_launching_any_code(self) -> None:
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        source = folder / "requirements.md"
        output = folder / "scenarios.json"
        source.write_text("Handle errors well.\n", encoding="utf-8")
        result = self.invoke("plan", "--requirements", str(source), "--out", str(output))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Review this prose requirement.", output.read_text(encoding="utf-8"))
        prior = output.read_bytes()
        source.write_text("A different requirement.\n", encoding="utf-8")
        self.assertEqual(
            self.invoke("plan", "--requirements", str(source), "--out", str(output)).returncode, 3
        )
        self.assertEqual(output.read_bytes(), prior)

    def test_plan_serialization_failure_leaves_no_destination(self) -> None:
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        source = folder / "requirements.md"
        output = folder / "out" / "scenarios.json"
        source.write_text(
            "```universal-tester-case\n"
            '{"id":"example","args":[],"assertions":'
            '[{"select":"stdout","op":"equals","expected":"\\ud800"}]}\n'
            "```\n",
            encoding="utf-8",
        )
        result = self.invoke("plan", "--requirements", str(source), "--out", str(output))
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertFalse(output.parent.exists())

    def test_invalid_verify_invocation_is_distinct_from_incomplete(self) -> None:
        result = self.invoke("verify")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("required", result.stderr)

    def test_verify_blocks_before_running_candidate(self) -> None:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        project = root / "candidate"
        project.mkdir()
        marker = root / "executed"
        (project / "app.py").write_text(
            f"from pathlib import Path\nPath({str(marker)!r}).touch()\n", encoding="utf-8"
        )
        requirements, plan, report = (root / name for name in ("req.md", "plan.json", "report.json"))
        requirements.write_text(
            "```universal-tester-case\n"
            '{"id":"run","args":[],"assertions":[{"select":"exit_code","op":"equals","expected":0}]}\n'
            "```\n",
            encoding="utf-8",
        )
        self.assertEqual(
            self.invoke("plan", "--requirements", str(requirements), "--out", str(plan)).returncode, 0
        )
        args = (
            "verify", "--project", str(project), "--requirements", str(requirements),
            "--scenarios", str(plan), "--report", str(report),
        )
        result = self.invoke(*args)
        self.assertEqual(result.returncode, 2, result.stderr)
        data = json.loads(report.read_text())
        self.assertEqual(data["execution"]["blocker"], "OFFLINE_BOUNDARY_UNAVAILABLE")
        self.assertEqual(data["verdict"], "INCOMPLETE")
        self.assertEqual(data["findings"][0]["scenario_id"], "run")
        self.assertFalse(data["execution"]["target_started"])
        self.assertFalse(marker.exists())
        self.assertEqual(self.invoke(*args).returncode, 3)
        self.assertEqual(json.loads(report.read_text()), data)

        alias = root / "candidate-alias"
        alias.symlink_to(project, target_is_directory=True)
        for destination in (project, alias):
            with self.subTest(destination=destination):
                rejected = self.invoke(*args[:-1], str(destination / "runs" / "report.json"))
                self.assertEqual(rejected.returncode, 3, rejected.stderr)
                self.assertIn("outside the original project", rejected.stderr)
                self.assertFalse((project / "runs").exists())
