# Product requirements

## Objective

Give a user independent, reproducible evidence that a Python CLI project satisfies the behavior in their original `requirements.md`. The tool should answer what passed, what contradicted a requirement, and what still needs evidence or clarification.

## MVP scope

- Read user-authored Markdown. Preserve its original text and locations. Interpret only supported, explicit expectations and surface ambiguity.
- Generate reviewable declarative scenario drafts for supported criteria. Derive expected behavior from requirements independently of the candidate implementation and its tests. Allow the operator to supply fixtures, command details, and assertion mappings for review.
- Verify trusted Python CLI projects in temporary working copies and fresh Python virtual environments. Support finite invocations, a fixed input stream, exit status, stdout and stderr assertions, and relative output-file assertions.
- Use local dependency artifacts where necessary. The MVP has no features that require external services or Internet access.
- Produce a versioned JSON report with evidence references, requirement coverage, and PASS, FAIL, or INCOMPLETE verdicts.

## Out of scope

Web UI, API server, other languages, interactive terminal sessions, persistent services, arbitrary test scripts, automated changes to requirements, engineering quality scoring, cybersecurity assessment, and agent orchestration. The MVP runs only projects the operator trusts.

## Functional acceptance criteria

| ID | User-visible behavior |
| --- | --- |
| UT-01 | Given a supported expectation, the scenario draft cites the exact requirement text and source location. Ambiguous, unsupported, and uncovered behavior is listed with reasons. |
| UT-02 | Given an edited requirements file, verification rejects scenarios linked to the old revision before launching the target. |
| UT-03 | Given a valid scenario and a prepared environment, verification runs the approved arguments in a temporary copy and records observed exits, output, and referenced files. |
| UT-04 | When offline dependencies are missing or evidence cannot be collected, the report identifies the affected requirement and its incomplete reason. |
| UT-05 | A demonstrated contradiction produces FAIL. PASS requires complete evidence for every accepted requirement. Mixed results retain both failed and incomplete findings. |
| UT-06 | After cleanup, the report and retained evidence remain readable, and every PASS or FAIL assertion links to sufficient evidence. |

## Release assumptions

The first supported environment is macOS with Python 3.12 or later. Projects are explicitly selected by the operator. A dependency-free fixture is the first delivery target. Local wheel provisioning follows before MVP completion. If guaranteed network denial becomes a release requirement, it needs a dedicated execution control and its own decision record.
