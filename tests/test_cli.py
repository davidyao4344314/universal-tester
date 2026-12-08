import subprocess
import sys
import unittest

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

    def test_planned_command_is_unavailable(self) -> None:
        result = self.invoke("verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments: verify", result.stderr)
