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

A reviewer can add the optional top-level `execution` member to the generated plan. Copy a candidate from `inspect` into `launch`. The optional `scenarios` object is keyed by case ID, with optional text `stdin` and `fixtures` mapping normalized workspace-relative paths to text.

```json
{
  "execution": {
    "launch": {"kind": "script", "name": "app.py"},
    "scenarios": {
      "version": {"stdin": "input\n", "fixtures": {"data/input.txt": "fixture\n"}}
    }
  }
}
```

`verify` checks that the selected launch appears in the project's inspection results and that the source-derived plan is unchanged. Existing plans without `execution` still validate. The CLI currently writes a blocked report and returns 2 while the offline backend is pending. Use a new report path outside the original project, including through directory symlinks.

Report schema version 2 gives every finding a `reason_code`. Unresolved findings put the original explanation in `detail`. Decisive findings carry an `evidence_id` and include small observed values when available, with `observed_complete` indicating whether the capture was truncated. An integrated backend retains referenced files in the report's sibling evidence directory.

| Exit code | Meaning for `verify` |
| --- | --- |
| 0 | PASS |
| 1 | FAIL |
| 2 | INCOMPLETE |
| 3 | Invalid invocation, invalid plan, or report could not be written |

Invalid arguments return 3 for all commands. For `verify`, 2 means an INCOMPLETE report was published. A future runner will record the target's exit status inside the observation.
