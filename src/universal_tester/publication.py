"""Publish a complete JSON document without overwriting existing output."""

import json
import tempfile
from pathlib import Path


def publish_json(destination: Path, document: dict) -> None:
    serialized = json.dumps(document, indent=2, ensure_ascii=False) + "\n"
    payload = serialized.encode("utf-8")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".universal-tester-") as temporary:
        staged = Path(temporary) / "document.json"
        staged.write_bytes(payload)
        destination.hardlink_to(staged)
