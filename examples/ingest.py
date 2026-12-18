"""Validate, insert and search a sample batch through the synchronous SDK."""

import json
from pathlib import Path

from retrieval_engine.sdk import RetrievalClient

rows = json.loads(Path(__file__).with_name("data").joinpath("chunks.json").read_text())
with RetrievalClient() as client:
    print(client.request("POST", "v1/ingestions/validate", json={"chunks": rows}))
    print(client.ingest(rows))
    print(client.retrieve("library hours"))
