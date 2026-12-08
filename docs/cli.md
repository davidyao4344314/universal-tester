# CLI specification

The CLI supports `--help`, `--version`, and `plan`, including through `python -m universal_tester`. The full verification command is planned.

```sh
universal-tester plan --requirements requirements.md --out scenarios.json
universal-tester inspect --project ./candidate
universal-tester verify --project ./candidate --requirements requirements.md \
  --scenarios scenarios.json --report runs/example/report.json
```

`plan` reads the source and creates a draft tied to its byte hash. It preserves source quotations and line spans. For example, this Markdown case specifies an output expectation:

```universal-tester-case
{"id":"version","args":["--version"],"assertions":[{"select":"stdout","op":"contains","expected":"1.2.0"}]}
```

Unstructured text remains unresolved, except in an explicitly labeled `## Context` section. Add explicit cases to the user-authored requirements and regenerate to resolve coverage. Plan validation re-derives the draft from the source and rejects edited expectations.

`inspect` reports launch candidates and dependency declarations from local metadata and filenames. It does not select or execute a command, or derive assertions from candidate files.

`verify` requires a reviewed plan with a matching requirements hash. Commands are stored as an approved Python entry point and argument list per scenario. The runner invokes the venv interpreter and preserves literal argument boundaries. A proposed optional `--wheelhouse DIR` selects local dependency artifacts. Outputs are written to an explicit run directory with report-relative evidence references. Existing output destinations are rejected.

| Exit code | Meaning for `verify` |
| --- | --- |
| 0 | PASS |
| 1 | FAIL |
| 2 | INCOMPLETE |
| 3 | Invalid invocation, invalid plan, or report could not be written |

The target's exit status is captured inside the observation. The scaffold currently follows argparse exit behavior. The table defines the future verification command contract.
