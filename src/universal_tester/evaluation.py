"""Evaluate user-authored assertions against supplied observations."""

from dataclasses import dataclass, field
from typing import Literal

Verdict = Literal["PASS", "FAIL", "INCOMPLETE"]


@dataclass(frozen=True)
class Capture:
    value: str | int | bool
    evidence_id: str
    complete: bool = True


@dataclass(frozen=True)
class Observation:
    scenario_id: str
    exit_code: Capture | None = None
    stdout: Capture | None = None
    stderr: Capture | None = None
    files: dict[str, Capture] = field(default_factory=dict)


def assertion_finding(assertion, observation):
    select, operator, expected = (assertion[key] for key in ("select", "op", "expected"))
    capture = None
    if observation is not None:
        capture = (
            observation.files.get(assertion["path"])
            if select == "file"
            else getattr(observation, select)
        )
    finding = {"assertion": assertion, "verdict": "INCOMPLETE", "reason": "EVIDENCE_UNAVAILABLE"}
    if capture is None or not capture.evidence_id.strip() or type(capture.value) is not type(expected):
        return finding
    matched = expected in capture.value if operator == "contains" else capture.value == expected
    if capture.complete or (operator == "contains" and matched):
        finding.update(
            verdict="PASS" if matched else "FAIL",
            reason="MATCH" if matched else "CONTRADICTION",
            evidence_id=capture.evidence_id,
        )
    else:
        finding.update(reason="EVIDENCE_TRUNCATED", evidence_id=capture.evidence_id)
    return finding


def evaluate(plan, observations: list[Observation]) -> dict:
    """Roll up a validated plan. Missing observations and prose remain visible."""
    by_id = {observation.scenario_id: observation for observation in observations}
    if len(by_id) != len(observations):
        raise ValueError("Multiple observations supplied for a scenario.")
    known = {scenario["id"] for scenario in plan["scenarios"]}
    if by_id.keys() - known:
        raise ValueError("Observation references an unknown scenario.")
    findings = [
        {
            "scenario_id": scenario["id"],
            "source": scenario["source"],
            **assertion_finding(assertion, by_id.get(scenario["id"])),
        }
        for scenario in plan["scenarios"]
        for assertion in scenario["assertions"]
    ]
    findings.extend(
        {**item, "verdict": "INCOMPLETE", "reason_code": "UNRESOLVED_REQUIREMENT"}
        for item in plan["unresolved"]
    )
    counts = {
        verdict: sum(item["verdict"] == verdict for item in findings)
        for verdict in ("PASS", "FAIL", "INCOMPLETE")
    }
    verdict: Verdict = "INCOMPLETE"
    if counts["FAIL"]:
        verdict = "FAIL"
    elif counts["PASS"] and not counts["INCOMPLETE"]:
        verdict = "PASS"
    return {"verdict": verdict, "counts": counts, "findings": findings}
