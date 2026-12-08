import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from universal_tester.evaluation import Capture, Observation
from universal_tester.runner import RunResult
from universal_tester.scenarios import draft
from universal_tester.verification import verify


class FixtureRunner:
    """Test the runner contract with a trusted local fixture and real observations."""

    def run(self, project, scenarios, bindings, evidence_dir):
        scenario, = scenarios
        inputs = bindings.scenarios[scenario["id"]]
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / "target"
            shutil.copytree(project, workspace)
            for path, text in inputs.fixtures.items():
                (workspace / path).write_text(text, encoding="utf-8")
            process = subprocess.run(
                [sys.executable, bindings.name, *scenario["args"]],
                input=inputs.stdin, capture_output=True, text=True, cwd=workspace,
                encoding="utf-8", timeout=5, check=True,
            )
        (evidence_dir / "stdout.txt").write_text(process.stdout, encoding="utf-8")
        return RunResult(True, [
            Observation(scenario["id"], stdout=Capture(process.stdout, "stdout.txt")),
        ])


class VerificationTests(unittest.TestCase):
    def test_one_reviewed_plan_passes_fails_and_blocks(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        project = root / "project"
        project.mkdir()
        script = project / "app.py"
        script.write_text(
            "import sys\nfrom pathlib import Path\n"
            "print(sys.argv[1] + input() + Path('fixture.txt').read_text())\n",
            encoding="utf-8",
        )
        requirements = root / "requirements.md"
        requirements.write_text(
            "```universal-tester-case\n"
            '{"id":"check","args":["a"],"assertions":'
            '[{"select":"stdout","op":"equals","expected":"abc\\n"}]}\n'
            "```\n",
            encoding="utf-8",
        )
        plan = draft(requirements)
        plan["execution"] = {
            "launch": {"kind": "script", "name": "app.py"},
            "scenarios": {"check": {"stdin": "b\n", "fixtures": {"fixture.txt": "c"}}},
        }
        scenarios = root / "plan.json"
        scenarios.write_text(json.dumps(plan), encoding="utf-8")

        passed = root / "pass.json"
        self.assertEqual(verify(project, requirements, scenarios, passed, runner=FixtureRunner()), 0)
        result = json.loads(passed.read_text())
        finding, = result["findings"]
        self.assertEqual(finding["verdict"], "PASS")
        evidence = root / result["execution"]["evidence_directory"] / finding["evidence_id"]
        self.assertEqual(evidence.read_text(), "abc\n")
        self.assertFalse((project / "fixture.txt").exists())

        script.write_text("print('wrong')\n", encoding="utf-8")
        failed = root / "fail.json"
        self.assertEqual(verify(project, requirements, scenarios, failed, runner=FixtureRunner()), 1)
        self.assertEqual(json.loads(failed.read_text())["findings"][0]["observed"], "wrong\n")

        blocked = root / "blocked.json"
        self.assertEqual(verify(project, requirements, scenarios, blocked), 2)
        execution = json.loads(blocked.read_text())["execution"]
        self.assertEqual(execution["blocker"], "OFFLINE_BOUNDARY_UNAVAILABLE")
        self.assertFalse(execution["target_started"])
