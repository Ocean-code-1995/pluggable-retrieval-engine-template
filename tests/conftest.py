"""Provide isolated copies of the reference ingestion batch."""

import json
from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def rows() -> list[dict[str, Any]]:
    """Load fresh synthetic passage dictionaries for each test."""
    data = json.loads(Path("examples/data/chunks.json").read_text())
    assert isinstance(data, list)
    return data
