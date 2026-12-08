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

    def test_help_describes_scaffold(self) -> None:
        result = self.invoke("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Universal Tester scaffold", result.stdout)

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
