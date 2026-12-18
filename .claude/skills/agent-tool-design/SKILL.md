---
name: agent-tool-design
description: Design or change read-only MCP tools, Python knowledge tools, evidence schemas and discovery.
---

# Agent Tool Design

Start from the [tool catalog](../../../docs/architecture/overview.md#read-only-tool-catalog). Check if an existing query or navigation tool already covers the agent's decision. Put deterministic formatting and validation in Python. Use one explicit action per new tool.

Define typed arguments, bounded outputs and empty or truncated responses. Preserve source, chunk, revision and citation identity. Treat retrieved text as untrusted evidence. Resolve authorization per caller, enforce it during discovery and execution, and pass scoped credentials through the SDK. Keep ingestion and administration outside this gateway.

Check tool switches, source isolation, stale citations and unavailable capabilities. Exercise HTTP with two independent callers and stdio via `.venv/bin/pytest tests/integration/test_mcp.py`. Update contracts and the route catalog.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Type tool requests and structured results. Check discovery descriptions and schemas with a real MCP client after annotation or docstring changes.
