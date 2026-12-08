# Architecture overview

**Implementation state:** The package exposes a help and version scaffold. The application modules described here are planned.

The planned data flow is `requirements + target → plan → offline runner → observations → evaluation → report`. The CLI coordinates the flow. Planning and evaluation operate on plain records, so neither requires a live target process. There is one verifier process and one sequential execution worker per run.

## Module boundaries

| Planned module | Owns | Contract |
| --- | --- | --- |
| `cli` | Argument parsing, user-facing diagnostics, command dispatch, tester exit code | `main(argv) → int` |
| `workflow` | Plan and run sequencing, run-level diagnostics, failure recovery | `plan(inputs) → VerificationPlan`, `verify(inputs) → RunReport` |
| `models` | Typed records and enum values shared across modules | Records in the [data model](data-model.md) |
| `requirements` | Markdown source tracking, supported case blocks, unresolved entries | `read_requirements(path) → RequirementsSpec` |
| `project` | Read-only target metadata and supported launch contract | `inspect_project(root, argv) → TargetSpec` |
| `planning` | Criterion and scenario derivation, review inputs, structural and source validation, coverage | `build_plan(spec, target) → VerificationPlan`, `validate_plan(plan, spec) → diagnostics` |
| `runner` | Snapshot, offline boundary, virtual environment, wheels, process and fixture lifecycle | `prepare(target, policy) → RunEnvironment`, `execute(environment, scenario) → Observation`, `close(environment) → CleanupResult` |
| `evaluation` | Assertions and verdict roll-up | `evaluate(plan, observations, run_diagnostics) → Findings` |
| `reporting` | Evidence capture sink and artifact publication | `publish(report, artifact_staging, out_dir) → ReportLocation` |

The project reader may resolve invocation syntax and metadata. Expected values come from requirements or a reviewed derivation anchored to them. The evaluator sees the plan and evidence. The report writer owns serialization and publication. Runner failures become observations or run diagnostics so those modules can represent failures during setup, execution, and cleanup.

## Planning lifecycle

1. Read requirements as bytes, hash the revision, and preserve source locations. Record possible requirements outside recognized cases as unresolved.
2. Inspect project metadata without importing code. Validate the requested launch shape. Do not run build hooks to discover entry points.
3. Convert supported cases into explicit inputs and assertions. Build a coverage index over every recorded criterion.
4. Publish the validated plan. A reviewer can inspect it and supply missing coverage where the requirements clearly define the behavior.

## Verification lifecycle

1. **Validate the request.** Validate plan version, IDs, source spans, and requirements digest. Reserve a new output directory exclusively before target execution. Validate that it lives outside all inputs. Ordinary usage errors stop here with exit code `3`.
2. **Enter the offline environment.** Record the policy and platform. Establish the namespace and confirm its expected configuration from the execution context. If this fails, leave scenarios unstarted and publish a blocker. [Offline execution ADR](adr/0002-offline-execution.md)
3. **Stage and provision.** Copy the target tree without following symlinks, rejecting symlinks and special files in v1. Exclude `.git`, known in-tree venvs and bytecode caches using documented names. Record a content manifest digest. Build a fresh venv with no system site packages. If a wheel manifest is supplied, verify hashes, install the exact local wheel files offline, and check dependency consistency.
4. **Execute.** Create a fresh working copy, home, and temp directory for each scenario. Materialize fixtures at validated relative paths inside the working tree. Use the staged project as the working directory, a controlled environment, and an argument vector without a shell. Use the venv's interpreter or installed console script. Keep one venv per run. Supported targets treat its installed contents as read-only.
5. **Observe and clean up.** Collect stdout and stderr concurrently up to configured capture limits, draining excess bytes and recording truncation. Capture only declared output paths via bounded reads of regular files. Record exit status, signal, and elapsed time. On timeout or interruption, signal the managed process group, escalate after a grace period, and reap the direct child. A process that detaches from the group lies outside the supported target contract. Record detected residue and cleanup failures. Clean up temporary workspace files after evidence capture. [Python subprocess](https://docs.python.org/3.12/library/subprocess.html)
6. **Evaluate and publish.** Compute assertion results, keep unresolved criteria visible, and write the report after finalizing evidence and cleanup diagnostics. An atomically written `report.json` marks a complete publication. An abrupt stop can leave an output directory with partial artifacts and no report. Use a fresh directory when retrying.

## Proposed limits for implementation

Use 30 seconds per scenario, 120 seconds for setup, and 10 minutes for the run as initial defaults. Cap stdout and stderr at 1 MiB each, each declared output file at 1 MiB, and retained evidence at 32 MiB per run. Report the effective limits and affected comparisons. Reaching the capture cap limits retained evidence. These caps do not impose a general disk or memory limit on the target process. Run the verifier in an operator-managed execution workspace with adequate disk limits. Milestone 3 validates the defaults and captures any changes in the runner contract.
