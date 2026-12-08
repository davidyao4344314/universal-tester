# Development conventions

Use Python 3.12 or later, source layout under `src/universal_tester`, type annotations on public functions, and the standard library where it serves the design. Keep parsing and evaluation separate from IO. Add an ADR when changing an execution assumption or report contract. Keep generated runs, virtual environments, and real project evidence out of Git.

Run local checks from the repository root.

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Initial testing strategy

- Unit tests use synthetic requirements, scenario definitions, and observations to test parsing, validation, and verdict rules without launching a project.
- CLI tests check argument parsing, exit codes, and output contracts. Use small fixtures with known expected behavior.
- Runner integration tests use disposable Python CLI fixtures in temporary copies. Exercise setup failures, timeouts, truncated evidence, and cleanup on the supported platform.
- Acceptance tests use requirements-authored expectations against independently selected passing and failing fixtures. Keep expected values separate from the candidate's code and tests.
