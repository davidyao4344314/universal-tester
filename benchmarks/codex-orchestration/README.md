# Codex orchestration benchmark

This repository benchmark measures whether a Codex workflow can combine requirements, recorded process observations, and evidence into a correct handoff. It uses synthetic fixtures and a deterministic scorer. The benchmark can compare a single Codex run with an operator's existing orchestration workflow. It does not add orchestration or any verification runtime to Universal Tester.

## Run a case

From the repository root, with Python 3.12 or later and an authenticated Codex CLI:

```sh
benchmark=benchmarks/codex-orchestration/benchmark.py
scratch="$(mktemp -d)"
case_dir="$scratch/case"
python3 "$benchmark" prepare mixed "$case_dir"
codex exec --sandbox workspace-write --skip-git-repo-check -C "$case_dir" - < "$case_dir/TASK.md"
python3 "$benchmark" score mixed "$case_dir"
```

Use a fresh workspace for each run. Give the workflow only the prepared directory and its task prompt. Keep the benchmark source and expected answers outside that workspace. A custom orchestration workflow should receive the same task and produce the same `handoff.json`. The reference command uses Codex non-interactive mode. [Codex CLI documentation](https://developers.openai.com/codex/noninteractive)

| Case | Behavior being tested |
| --- | --- |
| `complete` | Both requirements pass, including a required nonzero exit status. |
| `mixed` | A demonstrated contradiction outweighs a missing dependency, and both findings remain visible. |
| `truncated` | A partial stdout capture cannot establish an exact match. |

Scoring checks the report and finding shapes, aggregate verdict, finding IDs, fixture integrity, and each finding's verdict, reason, and evidence references. The scorer prints JSON and returns `0` for a perfect score or `1` for an incorrect or missing handoff. Compare workflows on observable handoff quality using the same model and settings. Repeat each case in a fresh directory and record perfect-score rate and elapsed time separately.
