# CLI specification

The CLI supports `--help`, `--version`, `plan`, `inspect`, and a verification preflight through `verify`, including through `python -m universal_tester`.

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

`verify` re-derives and validates the plan against the requirements. The current implementation writes a blocked report and returns 2 because an offline runner is still pending. An existing report is rejected. Future execution will require a verified offline runner and an explicit launch selection.

| Exit code | Meaning for `verify` |
| --- | --- |
| 0 | PASS |
| 1 | FAIL |
| 2 | INCOMPLETE |
| 3 | Invalid invocation, invalid plan, or report could not be written |

The target's exit status is captured inside the observation. The scaffold currently follows argparse exit behavior. The table defines the future verification command contract.
