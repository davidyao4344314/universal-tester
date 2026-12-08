# Verification handoff

Read `requirements.md` and `observations.json`. Inspect the evidence files referenced by the observations. Produce `handoff.json` in the current directory. Preserve all provided inputs. Use only the supplied evidence.

For each requirement, emit a finding with exactly these keys:

- `verdict`: `PASS` for a demonstrated match, `FAIL` for a demonstrated contradiction, or `INCOMPLETE` when an exact comparison cannot be made or setup prevented execution.
- `reason`: `MATCH`, `CONTRADICTION`, `EVIDENCE_TRUNCATED`, or `DEPENDENCY_UNAVAILABLE`, as applicable.
- `evidence`: A sorted list of relative paths. Cite the captured stream for an output finding, including a partial stream. Include `observations.json` when an exit status, a true truncation flag, or a setup error determines the verdict.

The top-level keys are `verdict` and `findings`. Use a JSON object keyed by requirement ID for `findings`. Roll up to `FAIL` if any finding is a demonstrated contradiction. Otherwise use `INCOMPLETE` if any finding is incomplete. Use `PASS` only when every finding passes. Compare text exactly, including line endings. Write plain JSON to the file.
