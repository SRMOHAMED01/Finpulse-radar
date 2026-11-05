"""Read-only access to the local JSONL serving tables."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def lakehouse_root() -> Path:
    return Path(os.getenv("LAKEHOUSE_PATH", "data/lakehouse"))


def read_table(layer: str, table: str) -> list[dict[str, Any]]:
    path = lakehouse_root() / layer / table
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise TypeError(f"Expected a JSON object at {path}:{line_number}")
            records.append(value)
    return records