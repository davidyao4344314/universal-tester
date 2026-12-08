# Development conventions

## Local workflow

Use CPython 3.12 for implementation. The documentation checkout needs Git and a Markdown reader. Milestone 1 introduces a `src/` layout and standard-library unit tests. It will document the exact local setup command once packaging exists. Network-boundary integration checks run on the supported Linux environment.

1. Create a branch for one milestone or a narrow change within it.
2. Update impacted contracts and add the smallest test that demonstrates the behavior.
3. Run `python -m unittest discover -s tests -v` once tests are present. Run `git diff --check` before review.
4. Include the tested fixture, applicable platform, and any outstanding verification in the change summary.

## Code and contract conventions

- Prefer standard-library modules, small typed records, and predictable file and process boundaries. Introduce a dependency only when its role and offline installation path are clear.
- Keep parsing, planning, and evaluation deterministic. Inject process, filesystem, and clock dependencies where needed for focused tests.
- Use argument vectors and explicit working directories at process boundaries. Keep temporary artifacts disposable and output paths separate from inputs.
- Put the tester's tests and fixtures under `tests/`; use small original fixture projects independent of target-supplied tests.
- Version plan and report formats. Update the examples, diagnostics, and compatibility notes when changing public behavior.
- Update the relevant ADR when a decision changes. Add a superseding ADR when the rationale or architecture changes materially.
- Keep captured evidence, local environments, and credentials out of Git. Keep example fixtures synthetic.
