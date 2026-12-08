# ADR 0003 · Reports and verdicts

Status: accepted for the initial design.

Write one versioned JSON report with relative references to retained evidence per run. Record requirements, plan, and candidate fingerprints, environment details, tool limits, and per-criterion outcomes. Record sufficient evidence before publishing the report. Capture bounded output and selected files, with truncation and missing evidence explicit. Evidence is kept locally in the requested run directory until the operator removes it.

Treat missing or ambiguous criteria as INCOMPLETE. An observed contradiction takes precedence in the aggregate FAIL verdict, while incomplete coverage remains visible in the report. PASS requires evidence across the entire accepted scope. Per-run files are sufficient for the MVP.
