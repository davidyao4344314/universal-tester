import tempfile
import unittest
from pathlib import Path

from universal_tester.inspection import inspect_project


class InspectionTests(unittest.TestCase):
    def test_declared_metadata_and_scripts_are_only_candidates(self):
        project = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (project / "pyproject.toml").write_text(
            '[project]\ndependencies = ["example>=1"]\n'
            '[project.scripts]\n"name" = "candidate:main"\n',
            encoding="utf-8",
        )
        (project / "candidate.py").write_text("raise RuntimeError('never executed')\n")
        (project / "test_candidate.py").write_text("expected = 'target-provided'\n")
        inspected = inspect_project(project)
        self.assertEqual(
            inspected["candidates"],
            [{"kind": "console", "name": "name"}, {"kind": "script", "name": "candidate.py"}],
        )
        self.assertTrue(inspected["requires_launch_selection"])
        self.assertEqual(inspected["declared_dependencies"], ["example>=1"])

    def test_symlinked_metadata_is_rejected(self):
        project = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (project / "pyproject.toml").symlink_to("elsewhere.toml")
        with self.assertRaisesRegex(ValueError, "regular file"):
            inspect_project(project)
