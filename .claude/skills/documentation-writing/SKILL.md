---
name: documentation-writing
description: Write how-to guides, API references, theory chapters and architecture explanations for this template.
---

# Documentation Writing

Identify the reader's question and use the [writing guide](../../../docs/development/documentation-guidelines.md). Verify defaults in the selected profile, models and route decorators. Distinguish an optional integration from a default and a proposed feature from current behavior.

Use synthetic examples with consistent passage IDs. Label illustrative vectors, measured scores, units and model revisions. For worked math show dimensions and intermediate values before the compact implementation. Update handbook tests and regenerate SVGs when figures change.

Link the page from the closest guide. Run the documented command in a clean environment when possible, `make theory-check` for handbook changes and `.venv/bin/pytest tests/contract/test_documentation.py` for routes or links.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Use PEP 257 summaries and Google-style sections. Document meaning, units, side effects and actionable failures. Check generated descriptions and run make docstrings-check.
