# Implementation roadmap

Implementation is ready to start at Milestone 1. The package and its smoke tests cover CLI help and version output.

## Milestone 1 — Requirements and model foundation

**Start here.** Create a branch and run the [scaffold checks](../README.md). Implement the shared records and requirements source reader under `src/universal_tester/`. Add the pure verdict roll-up with in-memory inputs. Use a requirements fixture with two repeated statements at distinct lines, one supported case block, one prose requirement requiring review, and one explicit context section.

**Done when:** the standard-library test suite verifies source text and line spans, digest changes, duplicate statement identity, unresolved prose, malformed input, and verdict precedence for empty and mixed scope. No CLI or process execution is required for this milestone.

## Milestone 2 — Plan generation and CLI parsing

Build read-only project inspection, deterministic scenario derivation, coverage validation, and the `plan` command. Parse both CLI request shapes and keep target argument boundaries intact. Publish plans without importing target code. This milestone uses Milestone 1 records.

**Done when:** a fixture project produces a repeatable plan with runnable scenarios and unresolved entries. Tests detect a stale plan, lost required case, bad reference, unsafe relative path, and unsupported launch. A target import marker stays untouched during planning.

## Milestone 3 — Offline runner

First establish that the trusted launcher can run under the intended Linux permissions and enforce the policy from [ADR 0002](adr/0002-offline-execution.md). Use original, trusted fixtures. Then implement temporary staging, local wheel verification, process execution, result capture, and cleanup. The runner can be exercised directly with in-memory scenarios from Milestone 1.

**Done when:** supported fixtures cover offline preflight, missing and compatible wheels, scenario state reset, output caps, timeout, interruption, and cleanup. Confirm offline policy for both setup and the target process tree. An unavailable boundary prevents either phase from executing target-supplied code.

## Milestone 4 — Evidence and verdict reporting

Evaluate typed observations against assertions, retain decisive evidence, and publish a versioned JSON report. Implement with recorded observations so development can run independently of the live runner.

**Done when:** tests cover all three verdicts, missing and truncated evidence, mixed outcomes, traceability, and interrupted publication. The report and referenced evidence remain readable after temporary workspace cleanup.

## Milestone 5 — End-to-end verification CLI

Connect planning, the runner, evaluation, and reporting. Add the installed entry point and a complete local usage example.

**Done when:** original fixture projects exercise the public CLI for each verdict, invalid requests, and partial failures. Reviewers can trace a failure from a requirements line to the exact assertion and evidence. Verify that the original project tree and requirements stay unchanged in supported runs.

## Open risks and validation

| Risk or assumption | Validation or disposition |
| --- | --- |
| The initial GitHub baseline assumed trusted offline targets on macOS. | The confirmed no-network scope drives the [Linux runner policy](adr/0002-offline-execution.md). macOS can still run the scaffold and platform-neutral development checks. |
| Natural-language coverage is limited. | In Milestone 2, try a small sample of real requirements documents. Track how often they need reviewer-authored cases. Revisit the product baseline if structured-case coverage is inadequate. |
| Namespace and launcher support vary by host. | Milestone 3 requires a supported Linux proof. If the environment cannot support it, revisit deployment through an ADR before shipping verification. |
| Targets are trusted, and process groups have a limited cleanup boundary. | Milestone 3 verifies ordinary descendants and cancellation. Detached processes and arbitrary untrusted code remain outside supported use. |
| Some target dependencies need a prebuilt wheel or native runtime libraries. | Test compatible and incompatible wheels. Document required operator inputs and the environment failure semantics. |
| Command output can contain sensitive information, and caps may remove decisive evidence. | Start with private per-run directories, bounded capture, synthetic fixtures, and operator-managed retention. Confirm publication permissions and explain the limits before release. |
| Time-sensitive behavior can vary with environment load. | Require a source-defined deadline and suitable conditions. Record duration and effective limits. Include controlled timing cases in runner validation. |
