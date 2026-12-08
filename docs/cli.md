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

Unstructured text remains unresolved, except in an explicitly labeled `## Context` section. Markdown comments outside fenced code are excluded from scenario derivation. Add explicit cases to the user-authored requirements and regenerate to resolve coverage. Plan validation re-derives the draft from the source and rejects edited expectations. A complete JSON plan is published atomically to a new path.

`inspect` reports launch candidates and dependency declarations from local metadata and filenames. It does not select or execute a command, or derive assertions from candidate files.

`verify` re-derives and validates the plan against the requirements. The current implementation writes a blocked report and returns 2 because an offline runner is still pending. Use a new report path outside the original project. This also applies to directories that resolve into the project through symlinks. Future execution will require a verified offline runner and an explicit launch selection.

| Exit code | Meaning for `verify` |
| --- | --- |
| 0 | PASS |
| 1 | FAIL |
| 2 | INCOMPLETE |
| 3 | Invalid invocation, invalid plan, or report could not be written |

Invalid arguments return 3 for all commands. For `verify`, 2 means an INCOMPLETE report was published. A future runner will record the target's exit status inside the observation.
