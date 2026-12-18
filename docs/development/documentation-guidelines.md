# Writing for template users

For module context, Google-style docstrings and annotated signatures, follow the [Python coding standards](python-coding-standards.md).

Choose the reader's task. A how-to starts with prerequisites and ends with a verifiable result. A reference records exact fields, limits and failure cases. An explanation traces a worked example and its assumptions. Keep proposed behavior in a plan until implemented.

Use paths relative to the document. Prefer synthetic records with stable IDs. Include the launch directory, profile, credentials required and possible external calls. Keep measured results separate from illustrative scores. Update the [route catalog](../api.md), contracts and tests together.

Use Mermaid for structural relationships and generated SVGs for quantitative illustrations. Pair editable Excalidraw scenes with PNG previews under the page's assets directory. Follow the [architecture example](../architecture/overview.md). Check legibility at normal reading size and give the preview descriptive alt text.

Run `make theory-check` for handbook changes and `.venv/bin/pytest tests/contract/test_documentation.py` for local links and the route catalog.
