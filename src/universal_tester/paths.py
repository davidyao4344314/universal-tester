"""Validate paths relative to a scenario workspace."""

from pathlib import PurePosixPath


def relative_file(value: object) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\0" in value:
        raise ValueError("Expected a relative file path.")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value or value == ".":
        raise ValueError("Expected a normalized relative file path.")
    return value
