# Universal Tester

Universal Tester is the independent functional verification step at the end of an AI-agent development workflow. It checks whether a Python command-line project satisfies the user's `requirements.md` and reports the observations behind each verdict.

## Repository status

This checkout contains the MVP product baseline, architecture decisions, interface contracts, roadmap, and testing strategy. The CLI, planner, runner, and reporting are planned. This checkout has no application package or runtime dependencies.

## Repository guide

| Document | Purpose |
| --- | --- |
| [PRD](PRD.md) | Product scope, functional requirements, and release acceptance |
| [Architecture](docs/architecture.md) | Module boundaries, run lifecycle, and execution policy |
| [Data model](docs/data-model.md) | Records, requirement-to-scenario mapping, and report schema |
| [CLI specification](docs/cli.md) | Commands, inputs, output, and exit status |
| [Architecture decisions](docs/adr/README.md) | Rationale, alternatives, and consequences |
| [Roadmap](docs/roadmap.md) | Milestones, risks, and the first implementation task |
| [Development conventions](CONTRIBUTING.md) | Local workflow, Python conventions, and review expectations |
| [Testing strategy](docs/testing.md) | Fixtures, test matrix, and release verification |

## Starting implementation

Read the PRD, decision index, and [Milestone 1](docs/roadmap.md#milestone-1--requirements-and-model-foundation). Start a branch with `git switch -c milestone-1-requirements`. Use CPython 3.12, add the initial package and tests, and implement the requirements reader and verdict functions first. Run the planned standard-library suite with `python -m unittest discover -s tests -v` once the first test files exist. The runner milestones require an appropriate Linux host.

The product accepts reviewed local Python targets. A copied work directory and virtual environment provide workspace and dependency separation. Arbitrary untrusted target code is outside the execution contract. See the [offline execution decision](docs/adr/0002-offline-execution.md).
