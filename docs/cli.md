# CLI specification

The scaffold supports `universal-tester --help` and `universal-tester --version`, including through `python -m universal_tester`. The commands below are proposed.

```sh
universal-tester plan --requirements requirements.md --out scenarios.json
universal-tester verify --project ./candidate --requirements requirements.md \
  --scenarios scenarios.json --report runs/example/report.json
```

`plan` reads the source and creates a draft tied to its byte hash. It reports which criteria need clarification or a manually authored assertion. The operator reviews the draft and supplies missing launch or fixture details before setting the plan's review status. It performs no target execution.

`verify` requires a reviewed plan with a matching requirements hash. Commands are stored as an approved Python entry point and argument list per scenario. The runner invokes the venv interpreter and preserves literal argument boundaries. A proposed optional `--wheelhouse DIR` selects local dependency artifacts. Outputs are written to an explicit run directory with report-relative evidence references. Existing output destinations are rejected.

| Exit code | Meaning for `verify` |
| --- | --- |
| 0 | PASS |
| 1 | FAIL |
| 2 | INCOMPLETE |
| 3 | Invalid invocation, invalid plan, or report could not be written |

The target's exit status is captured inside the observation. The scaffold currently follows argparse exit behavior. The table defines the future verification command contract.
