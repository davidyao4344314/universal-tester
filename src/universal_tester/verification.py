"""Validate verification inputs and publish a blocked-run report."""

import json
import platform
from pathlib import Path

from universal_tester.evaluation import evaluate
from universal_tester.publication import publish_json
from universal_tester.scenarios import unique_fields, validate


def verify(project: Path, requirements: Path, scenarios: Path, report: Path) -> int:
    root = project.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project must be a directory.")
    # Resolve directory aliases and preserve no-overwrite semantics at the destination.
    report = report.parent.resolve() / report.name
    if report.is_relative_to(root):
        raise ValueError("The report must be written outside the original project.")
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
    publish_json(report, result)
    return 2
