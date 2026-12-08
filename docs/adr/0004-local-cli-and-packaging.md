# ADR 0004 — Local CLI and wheel-based provisioning

**Status:** Adopted for the initial baseline.

## Context

The MVP needs a small distribution surface. Target projects can have local dependencies, and the verifier needs reproducible provisioning without fetching packages.

## Decision

Keep a single Python package with `plan` and `verify` commands. Start with standard-library tooling and plain JSON artifacts. Accept dependency-free script or module launches and Python console scripts or packages installed from an explicit set of local wheels. Use a pinned, complete manifest and check wheel hashes. Install exactly those wheels without dependency resolution, then check that the installed dependencies are satisfied. [pip local-only installation](https://pip.pypa.io/en/stable/user_guide/)

## Alternatives and consequences

An API or background service would add infrastructure beyond the local workflow. Automatically building target packages could execute build hooks and would require local build dependencies. Operators supply prebuilt wheels for projects that need them, including a wheel for a target exposed only through installation. Missing or incompatible wheels yield `INCOMPLETE`.
