# Product requirements

**Status:** Initial MVP baseline based on the supplied product brief, reconciled with the GitHub repository's initial product and engineering baseline. This file defines Universal Tester itself. A target's separate `requirements.md` defines the behavior being verified.

## Purpose and audience

A developer or verification operator runs Universal Tester after an AI agent produces software. The operator supplies the original user requirements, a local Python project, and the command used to start it. The operator needs a verdict that can be audited from a requirement through an independent scenario to captured evidence.

## MVP scope

- One local CLI for planning and verification.
- Python target projects launched as batch commands.
- UTF-8 Markdown requirements supplied in `requirements.md`.
- Temporary working copies and a fresh Python virtual environment for a verification run.
- Offline planning, dependency provisioning, and target execution.
- Functional verification with `PASS`, `FAIL`, and `INCOMPLETE`.

Web interfaces, API servers, other target languages, interactive sessions, long-running services, agent orchestration, engineering quality assessment, and cybersecurity assessment are outside the MVP.

## Functional requirements

| ID | Requirement | Release acceptance |
| --- | --- | --- |
| UT-01 | Read the supplied requirements without modifying them. | Each reported requirement has exact source text, a line span, and a document digest. |
| UT-02 | Identify independently verifiable criteria and flag ambiguity, unsupported behavior, and missing coverage. | The plan accounts for supported criteria and unresolved statements. Empty scope cannot pass. |
| UT-03 | Inspect target metadata and a supplied launch command. | Planning does not import or launch the project. Expectations remain traceable to the user's text. |
| UT-04 | Generate independent, inspectable scenarios. | An explicit Markdown case generates a runnable fixture and assertion. Any reviewed addition to a plan cites the source requirement. Project tests alone cannot establish coverage. |
| UT-05 | Execute supported scenarios offline in temporary working copies using a fresh venv. | A fixture verifies local-only dependencies and per-scenario state. If offline execution cannot be verified, the target never starts and the report records the blocker. |
| UT-06 | Collect evidence sufficient to check decisive findings. | A reviewer can trace each decisive assertion to its command, expected and observed values, and retained evidence. Missing decisive evidence yields `INCOMPLETE`. |
| UT-07 | Publish structured results that distinguish functional contradictions from blockers. | End-to-end fixtures demonstrate all three verdicts, their CLI exit codes, and a report that preserves both failure and incomplete coverage. |
| UT-08 | Preserve source inputs and handle recoverable execution failures. | The requirements and original target tree remain unchanged by ordinary supported runs. Failed or interrupted runs report useful evidence when publication is possible. |

## Initial release assumptions

The operator can work with a local project and supply prebuilt wheels when needed. The first supported execution environment is Linux x86-64 with CPython 3.12 and the network boundary described in [ADR 0002](docs/adr/0002-offline-execution.md). Automatic planning covers explicitly structured cases. Other normative text remains visible for reviewer input. The [roadmap](docs/roadmap.md#open-risks-and-validation) tracks these product and deployment assumptions.
