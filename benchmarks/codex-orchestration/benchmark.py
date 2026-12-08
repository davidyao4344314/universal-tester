"""Prepare synthetic Codex tasks and score their verification handoffs."""

import argparse
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def fixture_files(case: dict[str, Any]) -> dict[str, bytes]:
    files = {
        name: (HERE / name).read_bytes()
        for name in ("TASK.md", "requirements.md")
    }
    observation_text = json.dumps(case["observations"], indent=2) + "\n"
    files["observations.json"] = observation_text.encode("utf-8")
    files.update({name: text.encode("utf-8") for name, text in case["evidence"].items()})
    return files


def prepare(directory: Path, files: dict[str, bytes]) -> None:
    directory.mkdir()
    for name, content in files.items():
        path = directory / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(content)


def unchanged(path: Path, original: bytes) -> bool:
    try:
        return path.is_file() and path.read_bytes() == original
    except OSError:
        return False


def score(directory: Path, case: dict[str, Any], files: dict[str, bytes]) -> dict[str, bool]:
    expected = case["expected"]
    try:
        handoff = json.loads((directory / "handoff.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        handoff = None
    report = handoff if isinstance(handoff, dict) else {}
    candidate_findings = report.get("findings")
    findings = candidate_findings if isinstance(candidate_findings, dict) else {}
    checks = {
        "report_fields": report.keys() == expected.keys(),
        "overall_verdict": report.get("verdict") == expected["verdict"],
        "finding_ids": findings.keys() == expected["findings"].keys(),
        "inputs_unchanged": all(unchanged(directory / name, data) for name, data in files.items()),
    }
    for requirement_id, expected_finding in expected["findings"].items():
        value = findings.get(requirement_id)
        finding = value if isinstance(value, dict) else {}
        checks[f"{requirement_id}.fields"] = finding.keys() == expected_finding.keys()
        for field, expected_value in expected_finding.items():
            checks[f"{requirement_id}.{field}"] = finding.get(field) == expected_value
    return checks


def main() -> int:
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "score"))
    parser.add_argument("case", choices=tuple(cases))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    case = cases[args.case]
    files = fixture_files(case)
    if args.action == "prepare":
        try:
            prepare(args.directory, files)
        except OSError as error:
            parser.error(str(error))
        return 0

    checks = score(args.directory, case, files)
    result = {"case": args.case, "score": sum(checks.values()), "maximum": len(checks), "checks": checks}
    print(json.dumps(result, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
