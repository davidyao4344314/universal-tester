"""Derive verifiable cases from explicit, user-authored Markdown blocks."""

import hashlib
import json
import re
from pathlib import Path, PurePosixPath

CASE_START = "```universal-tester-case"
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
CASE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
COMMENT_OR_CODE = re.compile(r"(?P<comment><!--)|(?<!`)(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)")


def visible_text(line: str, in_comment: bool) -> tuple[str, bool]:
    """Remove comment text outside fenced blocks while retaining literal inline code."""
    parts = []
    while line:
        if in_comment:
            _, closer, line = line.partition("-->")
            if not closer:
                break
            in_comment = False
        else:
            token = COMMENT_OR_CODE.search(line)
            if token is None:
                parts.append(line)
                break
            parts.append(line[:token.start()])
            if token.group("comment"):
                in_comment = True
            else:
                parts.append(token.group())
            line = line[token.end():]
    return "".join(parts), in_comment


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"Duplicate JSON field: {key}")
        fields[key] = value
    return fields


def relative_file(value):
    if not isinstance(value, str) or not value or "\\" in value or "\0" in value:
        raise ValueError("Expected a relative file path.")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value or value == ".":
        raise ValueError("Expected a normalized relative file path.")
    return value


def parse_case(raw):
    case = json.loads(raw, object_pairs_hook=unique_fields)
    if not isinstance(case, dict) or set(case) - {"id", "args", "assertions"}:
        raise ValueError("A case must define id, args, and assertions.")
    identifier = case.get("id")
    if not isinstance(identifier, str) or not CASE_ID.fullmatch(identifier):
        raise ValueError("Invalid case ID.")
    args = case.get("args")
    if not isinstance(args, list) or not all(isinstance(arg, str) and "\0" not in arg for arg in args):
        raise ValueError("Case arguments must be strings without NULs.")
    assertions = case.get("assertions")
    if not isinstance(assertions, list) or not assertions:
        raise ValueError("A case needs at least one assertion.")
    for assertion in assertions:
        if not isinstance(assertion, dict):
            raise ValueError("An assertion must be an object.")
        select, op, expected = (assertion.get(key) for key in ("select", "op", "expected"))
        fields = {"select", "op", "expected"}
        if select == "file":
            fields.add("path")
            relative_file(assertion.get("path"))
        valid = (
            select == "exit_code" and op == "equals" and type(expected) is int
            or select in ("stdout", "stderr") and op in ("equals", "contains")
            and isinstance(expected, str) and (op != "contains" or bool(expected))
            or select == "file" and op == "exists" and type(expected) is bool
        )
        if set(assertion) != fields or not valid:
            raise ValueError("Unsupported or malformed assertion.")
    return case


def draft(path: Path) -> dict:
    raw = path.read_bytes()
    # Keep original line endings in citations and hash the exact bytes.
    lines = raw.decode("utf-8").splitlines(keepends=True)
    scenarios, unresolved = [], []
    identifiers = set()

    def cite(start, end):
        return {"start_line": start + 1, "end_line": end, "quote": "".join(lines[start:end])}

    index = 0
    in_context = False
    in_comment = False
    while index < len(lines):
        start = index
        line = lines[index].rstrip("\r\n")
        index += 1
        fence = FENCE.match(line) if not in_comment else None
        visible = line
        if not fence:
            visible, in_comment = visible_text(line, in_comment)
        if heading := re.match(r"^ {0,3}(#{1,6})\s+(.+)$", visible):
            if len(heading[1]) <= 2:
                in_context = len(heading[1]) == 2 and heading[2].strip() == "Context"
            continue
        if fence:
            marker, info = fence.groups()
            closing = re.compile(r"^ {0,3}" + re.escape(marker[0]) + r"{" + str(len(marker)) + r",}\s*$")
            while index < len(lines) and not closing.fullmatch(lines[index].rstrip("\r\n")):
                index += 1
            end = index
            if index < len(lines):
                index += 1
            if in_context:
                continue
            if line.strip() != CASE_START or info != "universal-tester-case":
                unresolved.append({"source": cite(start, index), "reason": "Unsupported Markdown block."})
                continue
            if end == len(lines):
                raise ValueError(f"Unclosed case at line {start + 1}.")
            case = parse_case("".join(lines[start + 1:end]))
            if case["id"] in identifiers:
                raise ValueError(f"Duplicate case ID: {case['id']}")
            identifiers.add(case["id"])
            scenarios.append({**case, "source": cite(start, index)})
        elif visible.strip() and not in_context:
            unresolved.append({"source": cite(start, index), "reason": "Review this prose requirement."})
    return {
        "schema_version": 1,
        "requirements_sha256": hashlib.sha256(raw).hexdigest(),
        "scenarios": scenarios,
        "unresolved": unresolved,
    }


def validate(path: Path, plan: dict) -> dict:
    """Re-derive the canonical plan so edited assertions and coverage cannot pass."""
    expected = draft(path)
    if not isinstance(plan, dict) or plan.get("requirements_sha256") != expected["requirements_sha256"]:
        raise ValueError("Requirements revision changed or plan is invalid.")
    if json.dumps(plan, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("The plan differs from its source requirements. Update the source and regenerate.")
    return expected
