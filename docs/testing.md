# Initial testing strategy

Use the standard-library `unittest` suite. Keep fast checks independent of the filesystem and subprocess where possible. Use temporary directories and small original Python fixtures for the checks that need real files or processes. The repository has scaffold smoke tests and a separate [Codex handoff benchmark](../benchmarks/codex-orchestration/README.md). Each implementation milestone adds its own checks.

## Test layers

| Layer | Fixtures and expectations |
| --- | --- |
| Requirements and planning unit tests | Explicit cases, heading and line spans, duplicate text, unsupported Markdown, malformed blocks, prose requiring review, stale digests, invalid references, path constraints, and deterministic coverage. |
| Evaluator unit tests | Table-driven match, contradiction, empty coverage, mixed outcomes, pre-launch blockers, invalid execution contexts, timeout semantics, and truncated output that can or cannot decide an assertion. |
| CLI and publication contract tests | Parser fixtures with spaces and target flags, exit-code mapping, stable JSON shape, evidence hashes and references, output collisions, and a report absent after simulated interrupted publication. |
| Linux runner integration tests | Dependency-free Python target, compatible and missing wheel sets, project-copy integrity, fixture reset, denied network access, cancellation, evidence size limits, and cleanup of ordinary descendants. |
| End-to-end tests | Original mini CLI projects with deliberate match, contradiction, ambiguity, and a setup blocker. Assert the installed command's exit code, report verdict, unchanged source tree, and evidence after workspace cleanup. |

## Initial fixtures

- A two-row CSV counter with a correct and an incorrect implementation. Both share the same requirements and independent test plan.
- A requirements document mixing a supported explicit case, ambiguous prose, unsupported behavior, and explicitly marked context.
- A Python CLI that reads stdin, writes one output file, and generates bounded stdout and stderr at the chosen limits.
- A target with a small local wheel dependency and a separate missing-wheel case. Build and stage the test wheel ahead of offline runner tests.
- A bounded slow command with an ordinary child process for timeout and interruption checks.

Validate the offline boundary using controlled local fixtures. On the supported host, demonstrate that a test listener is reachable from the control environment and unavailable from inside the execution environment. Verify both provisioning and target execution use the validated namespace and that a failed preflight starts neither. The automated suite uses no public network services.

Tests pass only when the report's decisive conclusions can be reconstructed from retained evidence. Failures caused by missing execution prerequisites remain distinguishable from application behavior. For the public CLI smoke test, rerun a plan against a corrected target and confirm that the requirements digest stays stable while the staged target digest changes.
