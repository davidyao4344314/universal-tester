"""Read launch metadata without importing or executing target code."""

import tomllib
from pathlib import Path

MAX_METADATA_BYTES = 256 * 1024


def inspect_project(project: Path) -> dict:
    root = project.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project must be a directory.")
    metadata = root / "pyproject.toml"
    package = {}
    if metadata.is_symlink():
        raise ValueError("Project metadata must be a regular file inside the project.")
    if metadata.exists():
        if not metadata.is_file():
            raise ValueError("Project metadata must be a regular file.")
        with metadata.open("rb") as stream:
            raw = stream.read(MAX_METADATA_BYTES + 1)
        if len(raw) > MAX_METADATA_BYTES:
            raise ValueError("Project metadata exceeds 256 KiB.")
        package = tomllib.loads(raw.decode("utf-8")).get("project", {})
        if not isinstance(package, dict):
            raise ValueError("Expected a project table.")
    scripts = package.get("scripts", {})
    dependencies = package.get("dependencies", [])
    dynamic = package.get("dynamic", [])
    if not isinstance(scripts, dict) or not all(isinstance(item, str) for item in scripts.values()):
        raise ValueError("Expected string-valued project scripts.")
    for values in (dependencies, dynamic):
        if not isinstance(values, list) or not all(isinstance(item, str) for item in values):
            raise ValueError("Expected string lists for project dependencies and dynamic fields.")
    candidates = [{"kind": "console", "name": name} for name in sorted(scripts)]
    candidates.extend(
        {"kind": "script", "name": path.name}
        for path in sorted(root.glob("*.py"))
        if path.name not in {"setup.py", "conftest.py", "__init__.py"}
        and not path.name.startswith("test_")
        and not path.is_symlink()
        and path.is_file()
    )
    return {
        "candidates": candidates,
        "requires_launch_selection": True,
        "declared_dependencies": dependencies,
        "dependency_metadata_dynamic": "dependencies" in dynamic,
    }
