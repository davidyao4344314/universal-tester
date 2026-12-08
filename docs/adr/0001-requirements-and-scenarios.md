# ADR 0001 — Requirements-driven scenario generation

**Status:** Adopted for the initial baseline.

## Context

Expectations must remain independent of the implementation under test. General prose can leave observable behavior or its conditions open to interpretation. The workflow also needs to work offline.

## Decision

Use a versioned declarative plan. The planner reads the authoritative Markdown document, preserves source locations, and materializes independent scenarios from explicit case blocks. It records unresolved prose for a reviewer. A reviewer can annotate the plan with independent fixtures and cases grounded in the original text. A requirements digest binds the plan to its source revision.

## Alternatives and consequences

A hosted model would require a network dependency. An offline model would add distribution, resource, and consistency costs. Relying on target-supplied tests could reproduce the target author's assumptions. Deterministic planning reduces those dependencies and makes output repeatable. Automatic coverage will be limited for freely written requirements. Reviewers must check that an edited expectation actually follows from its cited text.
