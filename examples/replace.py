"""Run after ingest.py against the local demo."""

import json
from pathlib import Path

from retrieval_engine.sdk import RetrievalClient

rows = json.loads(Path(__file__).with_name("data").joinpath("chunks.json").read_text())
row = rows[0]
row["source"]["revision"] = "2"
row["page_content"] = "Library hours are 10 am to 6 pm."
with RetrievalClient() as client:
    if not client.info()["replacement"]:
        raise SystemExit("Conditional replacement unavailable")
    print(
        client.request(
            "PUT",
            "v1/documents/guide/chunks",
            headers={"If-Match": "1"},
            json={"chunks": [row]},
        )
    )
    print(client.retrieve("library hours"))
