import json
from pathlib import Path

import pytest


@pytest.fixture
def rows():
    return json.loads(Path("examples/data/chunks.json").read_text())
