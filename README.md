# Universal Tester

Universal Tester is the independent functional verification step at the end of an AI-agent development workflow. It checks whether a Python command-line project satisfies the user's `requirements.md` and reports the observations behind each verdict.

## Repository status

This checkout contains the MVP product and engineering documentation and a Python scaffold that supports `--help` and `--version`. Requirements parsing, scenario generation, target execution, and verification reports are planned. The scaffold has no runtime dependencies.

```sh
PYTHONPATH=src python3 -m universal_tester --help
PYTHONPATH=src python3 -m universal_tester --version
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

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
| [Codex orchestration benchmark](benchmarks/codex-orchestration/README.md) | Three scored verification handoff cases |

## Starting implementation

Read the PRD, decision index, and [Milestone 1](docs/roadmap.md#milestone-1--requirements-and-model-foundation). Start a branch with `git switch -c milestone-1-requirements`. Use CPython 3.12 and extend the existing package with the requirements reader and verdict functions. Run the standard-library suite with `PYTHONPATH=src python3 -m unittest discover -s tests -v`. The runner milestones require an appropriate Linux host.

The product accepts reviewed local Python targets. A copied work directory and virtual environment provide workspace and dependency separation. Arbitrary untrusted target code is outside the execution contract. See the [offline execution decision](docs/adr/0002-offline-execution.md).
