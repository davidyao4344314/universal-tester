# Universal Tester

Universal Tester is a planned Python CLI for independently checking whether a Python CLI project satisfies the user's original requirements. It will turn `requirements.md` into reviewable scenarios, run them against a temporary project copy, and report what was verified, contradicted, or left unresolved.

The planner drafts scenarios from explicit Markdown cases and flags free-form requirements for review. `inspect` lists launch candidates. `verify` validates plans and reports `INCOMPLETE` until a verified offline runner is available.

## Start locally

Use Python 3.12 or later. The following commands run the scaffold and its tests from the repository root using only the standard library.

```sh
PYTHONPATH=src python3 -m universal_tester --help
PYTHONPATH=src python3 -m universal_tester --version
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

To use the installed `universal-tester` entry point, create a development venv and run `python -m pip install -e .` inside it. The editable install can require build tooling. The commands above work without that install.

## Engineering documents

- [Product requirements](PRD.md) define scope and release criteria.
- [Architecture and data models](docs/architecture.md) define module boundaries, execution lifecycle, and evidence contracts.
- [CLI specification](docs/cli.md) distinguishes the current commands from the proposed interface.
- [Architecture decisions](docs/adr/README.md) record the scenario, execution, and reporting choices.
- [Implementation roadmap](docs/roadmap.md) defines milestones and how to start the first one.
- [Development and testing](CONTRIBUTING.md) describe conventions and the test strategy.

Universal Tester is designed for trusted local projects. Verification requires a network-disabled runner. Temporary copies and Python venvs provide working-copy and dependency isolation.
