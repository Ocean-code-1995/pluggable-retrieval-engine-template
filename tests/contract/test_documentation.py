"""Check the published HTTP inventory against FastAPI's registered routes."""

import re
from pathlib import Path

from retrieval_engine.api.app import create_app


def test_api_catalog() -> None:
    """Check that registered routes appear in the API catalog."""
    schema = create_app().openapi()
    routes = {
        (method.upper(), path)
        for path, item in schema["paths"].items()
        for method in item
        if method
        in {"get", "post", "delete", "put", "patch", "head", "options", "trace"}
    }
    catalog = (
        Path("docs/api.md")
        .read_text()
        .split("## Route catalog")[1]
        .split("## Query and evidence")[0]
    )
    documented = set(re.findall(r"`([A-Z]+) (/[^\s`]*)`", catalog))
    assert routes == documented


def test_repository_document_links() -> None:
    """Verify that repository documentation points to existing local files."""
    pages = [
        Path("README.md"),
        Path("CONTRIBUTING.md"),
        Path("AGENTS.md"),
        *Path("docs").rglob("*.md"),
    ]
    for page in pages:
        for target in re.findall(r"\]\(([^)\s]+)\)", page.read_text()):
            if target.startswith(("https://", "http://", "#")):
                continue
            assert (page.parent / target.split("#")[0]).exists(), (page, target)
