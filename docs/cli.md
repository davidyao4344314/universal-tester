# CLI interface specification

The `universal-tester` scaffold supports `--help` and `--version`. The `plan` and `verify` commands below are planned.

## Plan

```sh
universal-tester plan \
  --project ./inventory --requirements ./requirements.md \
  --out ./verification-plan.json \
  -- python -m inventory
```

`--project` points to a local directory and `--requirements` points to the supplied Markdown file. `--out` must be a new plan file outside the project and other inputs. After `--`, the CLI accepts a base argument vector using `python -m package`, `python relative/script.py`, or the name of an installed Python console script. Scenario arguments are appended to the base vector. Shell pipelines and absolute executable paths are unsupported.

`plan` returns `0` when it publishes a valid plan, including when the plan lists unresolved criteria. It returns `3` for input, command-shape, or publication errors. Diagnostics point reviewers to unresolved source locations.

## Verify

```sh
universal-tester verify \
  --project ./inventory --requirements ./requirements.md \
  --plan ./verification-plan.json --out-dir ./verification-run
```

All four options shown are required. `--out-dir` must be new and outside the target and other input directories. Verification uses the launch contract already in the plan. A requirements change requires a new plan. A changed target snapshot can be verified against the existing plan.

Optional `--wheelhouse DIR` and `--wheel-manifest FILE` are used together for provisioning. The manifest is UTF-8 JSON with a `wheels` array of objects containing `filename` and `sha256`. Supply each required wheel exactly once, including transitive runtime dependencies and a target wheel where needed. Filenames are basenames under the wheelhouse. User-provided paths, URLs, and build directives are outside the manifest format. Compatibility and dependency consistency are checked inside the offline environment.

`verify` publishes a short summary on stdout and diagnostics on stderr. Machine consumers read `report.json`. The target's stdout and stderr go to the evidence bundle.

| Exit code | Result |
| --- | --- |
| `0` | Published `PASS` |
| `1` | Published `FAIL` |
| `2` | Published `INCOMPLETE` |
| `3` | Invalid request or result could not be published |

Malformed input, stale plans, and output directory collisions are invalid requests. A valid request blocked by the execution environment, unavailable wheels, or target startup can publish `INCOMPLETE`. If publication itself fails, stderr identifies the error and no final report is promised. A graceful interruption attempts publication with completed findings and an interruption diagnostic.

Both commands expose `--help`. CLI tests cover paths with spaces, argument separation, stale inputs, output collisions, and the distinction between the target's exit code and the verifier's exit code.
