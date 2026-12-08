"""Validate verification inputs and publish a blocked-run report."""

import json
import platform
import tempfile
from pathlib import Path

from universal_tester.evaluation import evaluate
from universal_tester.scenarios import unique_fields, validate


def verify(project: Path, requirements: Path, scenarios: Path, report: Path) -> int:
    root = project.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project must be a directory.")
    plan = validate(
        requirements,
        json.loads(scenarios.read_text(encoding="utf-8"), object_pairs_hook=unique_fields),
    )
    # No verified offline backend is wired in. A host venv cannot serve as one.
    result = {
        "schema_version": 1,
        "requirements_sha256": plan["requirements_sha256"],
        "execution": {
            "platform": platform.system(),
            "target_started": False,
            "blocker": "OFFLINE_BOUNDARY_UNAVAILABLE",
            "message": "Verification requires a verified network-disabled runner.",
        },
        **evaluate(plan, []),
    }
    report.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=report.parent, prefix=".universal-tester-") as temporary:
        complete = Path(temporary) / "report.json"
        complete.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        # Publish the complete file atomically and reject an existing report.
        report.hardlink_to(complete)
    return 2
