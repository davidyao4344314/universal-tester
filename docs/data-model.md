# Core data model

This document defines the proposed v1 contracts. Internal record names describe responsibilities. Plan and report field names are the public JSON contract and gain compatibility tests before release.

## Requirements and scenario derivation

`RequirementsSpec` stores the source path, SHA-256 of exact UTF-8 bytes, and ordered `RequirementRef` records. A reference holds an ID, heading, inclusive 1-based line span, and exact source excerpt. A `Criterion` holds its ID, requirement ID, precise observable expectation or unresolved reason, and scenario coverage.

For automatic derivation, a `### REQ-<ID>` heading introduces a requirement. A fenced `universal-tester-case` JSON object under the heading states an explicit executable case. The block is part of the user-authored requirement. Each case generates one scenario, and each assertion generates one criterion with a citation to the block. Treat remaining prose paragraphs and list items as potentially normative and record them as unresolved. Ignore Markdown headings by themselves and text the author explicitly places under a top-level `## Context` section, up to its next peer or parent heading. A reviewer can map free prose to an assertion or identify it as explanatory with a recorded reason. Prose and a block that conflict require clarification against the source.

For a target launched with `python -m inventory`, a requirement block might contain the following JSON. The fixture includes two data rows and the output expectation specifies the newline.

```json
{
  "id": "count-two-rows",
  "args": ["count", "input.csv"],
  "fixtures": [{"path": "input.csv", "text": "name\nAda\nLin\n"}],
  "assertions": [{"select": "stdout", "op": "equals", "expected": "2\n"}]
}
```

V1 accepts string arguments, optional UTF-8 stdin, and text fixtures with normalized relative paths. A scenario may request a lower timeout than the run policy. Assert exact exit code, exact or contained stdout and stderr text, file existence, exact file text, or a maximum integer `duration_ms` for an explicitly defined batch deadline. Measure duration from launch until completion using a monotonic clock. Decode text as strict UTF-8, without trimming or normalizing newlines. Reject absolute paths, traversal, collisions, and paths outside the staged project. Missing data, ambiguous requirements, and unsupported interaction types remain explicit diagnostics.

## Plan JSON v1

| Field | Contract |
| --- | --- |
| `schema_version` | Integer `1`. |
| `source` | Requirements display path and SHA-256. |
| `launch` | Launch kind (`module`, `script`, or `console`) and base argv. Relative launch references are resolved against the verification project or its venv. |
| `requirements[]` | Requirement references in source order. |
| `criteria[]` | Criterion IDs, requirement IDs, source spans, observable expectations, and any unresolved reason. |
| `scenarios[]` | Scenario IDs, args, fixtures, optional stdin and timeout, and assertions. Each assertion includes an assertion ID, criterion ID, observation selector, operator, and typed expected value. A file selector includes a relative path. |
| `diagnostics[]` | Reason code, message, and affected IDs where applicable. |

Coverage follows scenario assertions back to criteria. Every normative criterion has at least one applicable assertion or a documented unresolved reason. Reject a malformed plan, stale digest, unknown reference, mismatched source location, or change to an explicit case's required assertion before execution. A reviewed assertion for free prose needs a traceable source span and a clear justification in its criterion. Structural validation can verify the source anchor. Semantic agreement remains a human review responsibility. The plan binds expectations and invocation to the requirements revision and can be applied to a later project snapshot.

## Observations and decisions

- `Observation` stores scenario ID, effective argv, termination kind, exit code or signal when available, duration, capture state, and evidence IDs. A scenario that never starts has an observation with a blocker and no exit status.
- `EvidenceRef` stores an ID, artifact kind, path relative to the report directory, byte count, SHA-256, and capture state such as `complete`, `truncated`, or `unavailable`. A bounded structured observation can provide evidence for an exit code or a proven file absence.
- `Finding` stores a criterion or assertion ID, verdict, reason code, expected and observed values where reportable, and supporting evidence IDs.

Publish `PASS` for an evidenced match and `FAIL` for an evidenced contradiction. A comparison that needs missing data is `INCOMPLETE`. For example, a captured positive containment match can be decisive in a truncated stream. A negative containment result requires the full stream. A tool timeout only proves functional failure when the requirement specifies an applicable deadline and the retained observation demonstrates it was missed.

Roll up assertions to criteria, criteria to requirements, and requirements to the run. A valid `FAIL` takes precedence and all incomplete findings remain visible. Otherwise, any unresolved coverage, invalid run condition, or empty scope produces `INCOMPLETE`. Fully covered, nonempty scope with valid decisive passes produces `PASS`. Before rolling up, invalidate an observation if its execution context or evidence cannot support its conclusion.

## Report JSON v1

| Field | Contract |
| --- | --- |
| `schema_version`, `run_id`, `started_at`, `finished_at` | Integer version `1`, unique run ID, and UTC timestamps. |
| `inputs` | Requirements and plan SHA-256 digests, staged target digest when available, and launch details. |
| `execution` | Platform and Python, namespace check outcome, installed wheels and hashes, applied limits, setup and cleanup outcomes, and interruption state. |
| `requirements[]` | Requirement references, criterion verdicts, scenario links, and unresolved reasons. |
| `scenarios[]` | Observation and assertion findings for every planned scenario, including skipped scenarios. |
| `evidence[]` | Evidence reference records for retained artifacts. Paths resolve relative to `report.json`. |
| `summary` | Overall verdict, counts by criterion verdict, and run-level blocker codes. |

Initial reason codes include `AMBIGUOUS_REQUIREMENT`, `NO_SUPPORTED_CASE`, `UNSUPPORTED_BEHAVIOR`, `OFFLINE_BOUNDARY_UNAVAILABLE`, `DEPENDENCY_UNAVAILABLE`, `TARGET_LAUNCH_ERROR`, `TIMEOUT`, `INTERRUPTED`, `EVIDENCE_UNAVAILABLE`, and `CLEANUP_ERROR`. Each code carries a human-readable message.
