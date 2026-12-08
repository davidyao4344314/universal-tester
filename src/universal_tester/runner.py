"""Boundary for collecting observations under a verified offline backend."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from universal_tester.evaluation import Observation
from universal_tester.execution import ExecutionBindings


@dataclass(frozen=True)
class RunResult:
    target_started: bool
    observations: list[Observation] = field(default_factory=list)
    blocker: str | None = None
    message: str | None = None


class OfflineRunner(Protocol):
    def run(
        self, project: Path, scenarios: list[dict], bindings: ExecutionBindings, evidence_dir: Path
    ) -> RunResult:
        """Run only under a verified offline boundary and retain evidence under evidence_dir."""
