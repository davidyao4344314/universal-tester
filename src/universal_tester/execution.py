"""Validated operator inputs for launching requirement-derived scenarios."""

from dataclasses import dataclass, field

from universal_tester.paths import relative_file


@dataclass(frozen=True)
class ScenarioInputs:
    stdin: str | None = None
    fixtures: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ExecutionBindings:
    kind: str
    name: str
    scenarios: dict[str, ScenarioInputs]


def read_bindings(value: object, scenario_ids: set[str]) -> ExecutionBindings:
    if not isinstance(value, dict) or set(value) - {"launch", "scenarios"}:
        raise ValueError("Expected execution bindings with a launch selection.")
    launch = value.get("launch")
    if not isinstance(launch, dict) or set(launch) != {"kind", "name"}:
        raise ValueError("Expected a launch kind and name.")
    kind, name = launch["kind"], launch["name"]
    if kind not in ("console", "script") or not isinstance(name, str) or not name.strip():
        raise ValueError("Expected a console or script launch candidate.")
    relative_file(name)
    if "/" in name:
        raise ValueError("Expected a root-level launch candidate name.")

    scenarios = value.get("scenarios", {})
    if not isinstance(scenarios, dict) or scenarios.keys() - scenario_ids:
        raise ValueError("Execution bindings reference an unknown scenario.")
    inputs = {}
    for identifier, settings in scenarios.items():
        if not isinstance(settings, dict) or set(settings) - {"stdin", "fixtures"}:
            raise ValueError(f"Invalid execution inputs for scenario {identifier}.")
        stdin = settings.get("stdin")
        if stdin is not None and not isinstance(stdin, str):
            raise ValueError(f"Expected text stdin for scenario {identifier}.")
        fixtures = settings.get("fixtures", {})
        if not isinstance(fixtures, dict) or not all(isinstance(text, str) for text in fixtures.values()):
            raise ValueError(f"Expected fixture paths mapped to text for scenario {identifier}.")
        for path in fixtures:
            relative_file(path)
            if kind == "script" and (path == name or path.startswith(name + "/")):
                raise ValueError("A fixture cannot replace the launch script.")
        inputs[identifier] = ScenarioInputs(stdin, fixtures)
    return ExecutionBindings(kind, name, inputs)
