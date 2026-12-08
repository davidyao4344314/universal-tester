# ADR 0002 · Trusted local execution

Status: accepted for the initial design.

Support trusted, operator-supplied Python CLI projects on macOS first. Use temporary copies, a fresh venv for each verification run, and explicit Python argument vectors. Exclude generated directories and local credentials from default snapshots. Check fixtures and only retain declared evidence. Test with dependency-free fixtures first, then permit installation from an operator-supplied local wheelhouse without downloading or building source distributions.

The project runs with the operator's filesystem and network permissions. A venv isolates Python dependencies. A temporary copy supports reproducible execution and cleanup. The MVP expects targets to work offline and records this assumption. Enforced network denial, arbitrary untrusted code, and stronger resource confinement require a separate runner design. If any becomes mandatory, revisit this ADR before enabling that execution mode.
