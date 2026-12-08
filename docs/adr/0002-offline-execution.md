# ADR 0002 — Offline execution boundary

**Status:** Adopted pending the Milestone 3 runner feasibility check.

## Context

The MVP does not support network access. A temporary project copy and a venv provide a working copy and dependency isolation. Supported targets are operator-reviewed Python CLI projects. Arbitrary untrusted code and sandbox guarantees are outside scope. [Python venv](https://docs.python.org/3.12/library/venv.html)

## Decision

Start with Linux x86-64 and CPython 3.12. Use a provisioned, dedicated Linux execution environment with a fresh network namespace for each run. Put dependency setup and target execution inside that namespace. The supported profile provides no non-loopback network devices and keeps loopback down. A trusted launcher creates and checks the namespace before provisioning, supplies no inherited network descriptors or proxy configuration, and starts target processes without network administration permissions. If the boundary cannot be established or verified, skip target execution and report `INCOMPLETE`. Local IPC and host resources remain outside the namespace's network guarantee. Use a trusted operator-controlled environment with no exposed network-forwarding services or sensitive host mounts. [Linux network namespaces](https://www.man7.org/linux/man-pages/man7/network_namespaces.7.html)

## Alternatives and consequences

The initial GitHub design assumed trusted offline targets on macOS. An application-level environment flag or pip's offline settings would leave target runtime network access available, so Linux namespace enforcement is the verification baseline for the confirmed no-network scope. A general-purpose sandbox would broaden the project beyond functional verification. The namespace approach limits supported hosts and requires a feasibility check for launcher privileges and process cleanup. An unsupported host can still plan scenarios. Verification reports an unavailable execution boundary.
