"""Validate verification inputs and publish a blocked-run report."""

import json
import platform
from pathlib import Path

from universal_tester.evaluation import evaluate
from universal_tester.execution import read_bindings
from universal_tester.inspection import inspect_project
from universal_tester.publication import publish_json
from universal_tester.runner import OfflineRunner, RunResult
from universal_tester.scenarios import unique_fields, validate


def verify(
    project: Path,
    requirements: Path,
    scenarios: Path,
    report: Path,
    *,
    runner: OfflineRunner | None = None,
) -> int:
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
    bindings = None
    if "execution" in plan:
        bindings = read_bindings(plan["execution"], {item["id"] for item in plan["scenarios"]})
        if {"kind": bindings.kind, "name": bindings.name} not in inspect_project(root)["candidates"]:
            raise ValueError("The selected launch is not an inspected project candidate.")

    evidence_directory = None
    if runner is None:
        run = RunResult(
            False, blocker="OFFLINE_BOUNDARY_UNAVAILABLE",
            message="Verification requires a verified network-disabled runner.",
        )
    elif bindings is None:
        run = RunResult(
            False, blocker="LAUNCH_SELECTION_REQUIRED",
            message="Select a launch candidate in the scenario plan.",
        )
    else:
        if report.exists() or report.is_symlink():
            raise FileExistsError(f"Report already exists: {report}")
        # Reserve a dedicated evidence directory before starting a target. If the
        # report fails to publish, retain evidence for diagnosis.
        evidence = report.with_name(report.name + ".evidence")
        evidence.mkdir(parents=True, exist_ok=False)
        evidence_directory = evidence.name
        run = runner.run(root, plan["scenarios"], bindings, evidence)

    evaluation = evaluate(plan, run.observations)
    if run.blocker and evaluation["verdict"] == "PASS":
        evaluation["verdict"] = "INCOMPLETE"
    result = {
        "schema_version": 2,
        "requirements_sha256": plan["requirements_sha256"],
        "execution": {
            "platform": platform.system(),
            "target_started": run.target_started,
            "blocker": run.blocker,
            "message": run.message,
            "evidence_directory": evidence_directory,
        },
        **evaluation,
    }
    publish_json(report, result)
    return {"PASS": 0, "FAIL": 1, "INCOMPLETE": 2}[result["verdict"]]
