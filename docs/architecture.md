# Architecture

Universal Tester is a single local Python process that reads requirements and a scenario plan, launches finite subprocesses, and writes a report. The CLI composes the modules. Modules that parse requirements or evaluate assertions have no dependency on subprocess execution.

## Module responsibilities

| Module | Contract |
| --- | --- |
| `requirements` | `read_requirements(path) -> RequirementSet`. Read Markdown, derive source references, and preserve the source hash. |
| `scenarios` | `draft(requirements) -> ScenarioPlan` and `validate(plan, requirements) -> CoveragePlan`. Propose supported assertions and validate provenance, inputs, and coverage. |
| `inspection` | `inspect_project(project) -> dict`. Read declared console scripts, dependencies, and root-level Python filenames. Return candidate launches for operator selection. |
| `workspace` | `prepare(project, policy) -> RunEnvironment`. Copy the candidate, provision the venv, and manage cleanup. |
| `runner` | `execute(scenario, environment) -> Observation`. Run an argument vector, enforce time and capture limits, and collect evidence. |
| `evaluation` | `evaluate(coverage, observations) -> VerificationResult`. Compare recorded values to approved assertions and aggregate verdicts. |
| `reporting` | `write_report(result, destination) -> Path`. Serialize a versioned report and publish it after evidence has been written. |
| `__main__` | Parse the CLI and map outcomes to exit codes. Dispatch only the explicitly chosen command. |

Scenario drafting and validation, metadata inspection, the pure evaluator, and the offline verification preflight are implemented. Workspace preparation, target execution, and evidence artifact collection remain planned. The full interfaces below describe the intended execution lifecycle.

## Core records

| Record | Required information |
| --- | --- |
| `RequirementSet` | Source path, byte hash, and ordered requirement references. |
| `RequirementRef` | ID scoped to the source revision, exact quote, and one-based source line span. Identical text in different places remains distinguishable. |
| `ScenarioPlan` | Schema version, requirements hash, scenarios, unresolved criteria, and review status. |
| `Scenario` | ID, cited requirement IDs, Python entry point and argument list, fixture inputs, optional fixed stdin, timeout, and assertions. |
| `Assertion` | ID, cited requirement, observable field, supported comparison, expected value, and justification tied to the quoted text. |
| `Observation` | Scenario and attempt IDs, termination reason, exit status when available, duration, capture and truncation indicators, and artifact references. |
| `Finding` | Requirement and assertion IDs, expected and observed values, verdict, reason, and evidence references. |
| `RunReport` | Schema version, run ID, requirements and plan hashes, candidate fingerprint and its scope, environment and limits, observations, findings, unresolved reasons, counts, and overall verdict. |

Initial comparisons cover exit status, exact text or literal substrings in stdout or stderr, and existence or exact contents of relative output files. A comparison that depends on an unretained portion of an output stream is incomplete.

## Verification lifecycle

1. Read the Markdown and draft assertions supported by explicit user expectations. Record unresolved requirements. Operator review confirms the mapping and supplies launch and fixture details.
2. Validate the approved plan against the current requirements hash. Resolve declared project and fixture paths. Reject paths that escape the intended input root and preserve argument boundaries.
3. Create a temporary copy and a fresh venv. Prepare dependencies from explicitly supplied local wheels. Record configuration and setup errors.
4. Execute each scenario from a fresh working copy using the venv interpreter and a bounded subprocess. Use an explicit argument list. Bound output, runtime, and child process cleanup. Mark unavailable observations incomplete.
5. Evaluate assertions using the captured observations. A nonzero target exit can satisfy a requirement if the expected behavior specifies it.
6. Write bounded evidence outside the temporary workspace before publishing the JSON report. Store references relative to the report, with size and digest. Remove temporary files after execution and report any cleanup error.

## Verdict rules

A valid observation contradicting an approved assertion yields FAIL. A criterion without sufficient execution evidence yields INCOMPLETE. A run has a PASS only when the requirements scope is nonempty and every in-scope criterion has passing evidence. FAIL takes precedence in a mixed run, with incomplete findings still visible. Infrastructure failures are recorded as execution errors and leave affected criteria incomplete.
