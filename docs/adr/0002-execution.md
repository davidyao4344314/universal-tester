# ADR 0002 · Trusted local execution

Status: accepted for the initial design.

Support trusted, operator-supplied Python CLI projects on macOS first. Use temporary copies, a fresh venv for each verification run, and explicit Python argument vectors. Exclude generated directories and local credentials from default snapshots. Check fixtures and only retain declared evidence. Test with dependency-free fixtures first, then permit installation from an operator-supplied local wheelhouse without downloading or building source distributions.

Verification requires a separately verified network-disabled runner. The CLI returns `INCOMPLETE` with `OFFLINE_BOUNDARY_UNAVAILABLE` before starting the target when that requirement cannot be met. The actual runner and its supported execution platform remain pending a feasibility test. Local planning and inspection work on macOS. A venv isolates Python dependencies and a temporary copy supports repeatable execution and cleanup. Arbitrary untrusted code remains outside scope.
