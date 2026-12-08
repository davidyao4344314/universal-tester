# Implementation roadmap

| Milestone | Deliverable | Exit check |
| --- | --- | --- |
| 0. Repository baseline | Engineering documents, package entry point, and smoke tests. | Help and version commands run from a clean checkout. |
| 1. Requirements and verdicts | Requirement references, proposed evidence types, coverage and pure verdict evaluation. | Preserve exact quotes and spans. Test duplicate text, empty scope, contradictory evidence, unsupported criteria, and mixed outcomes. |
| 2. Scenario authoring | Declarative plan format, limited draft generation, and review-time validation. | Flag unsupported prose. Reject stale hashes, unknown references, and assertions that lack a requirement citation. |
| 3. Workspace and runner | Temporary copy, venv preparation, local wheels, bounded process execution and cleanup. | Disposable fixtures prove normal exits, missing wheels, partial capture, timeout, and cleanup. |
| 4. CLI and reports | Wire `plan` and `verify` to the approved contracts. | Check exit codes, atomic writes, evidence references, and correct behavior after workspace cleanup. |
| 5. Independent MVP acceptance | Run the same requirement-derived scenarios against matching and deliberately incorrect fixture applications. | Confirm divergent verdicts, traceability, and explicit incomplete outcomes. |

## Start milestone 1

1. Run the scaffold commands in the README to establish a baseline.
2. Add `src/universal_tester/requirements.py` and test preservation of the source hash, exact text, and line ranges with small Markdown fixtures.
3. Define the minimal observation, finding, and verdict records in alignment with the architecture. Add a pure evaluator tested with fabricated observations. Keep process execution out of this milestone.
4. Verify with `PYTHONPATH=src python3 -m unittest discover -s tests -v`. Use the milestone 1 exit checks before starting scenario generation.

Open risks include over-interpreting free-form prose, treating an unsupported project as verified, retaining sensitive stdout, and leaving descendant processes after a timeout. Close each risk with tests at the milestone where the corresponding behavior first appears.
