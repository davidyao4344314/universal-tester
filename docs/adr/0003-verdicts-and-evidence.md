# ADR 0003 — Verdicts and evidence artifacts

**Status:** Adopted for the initial baseline.

## Context

An operator needs to distinguish an observed target contradiction from an execution problem or uncovered requirement. Review should remain possible after temporary work is removed.

## Decision

Use a versioned JSON report and bounded evidence files in one local output directory. Link decisive assertion results to exact requirement revisions and sufficient retained observations. If any valid decisive finding contradicts a criterion, roll up to `FAIL`. Otherwise, unresolved coverage or insufficient evidence yields `INCOMPLETE`. `PASS` requires nonempty, fully observed scope and a valid run.

## Alternatives and consequences

A text summary by itself would lose traceability. A database would add storage lifecycle and deployment work. Per-run files are portable and easy to inspect. They need an explicit policy for output bounds, permissions, and handling sensitive target output. The report is written last and marks a published result.
