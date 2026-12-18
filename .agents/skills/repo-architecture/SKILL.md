---
name: repo-architecture
description: Place modules and review Python design, dependency boundaries or refactors in the engine and contracts.
---

# Repo Architecture

Start at the [dependency rules](../../../docs/architecture/overview.md#dependency-rules). Trace one request from a public entry point through bootstrap to its use case and ports before choosing a home for new behavior.

Keep scoring and identity independent of transports. Put workflow decisions in application, interchangeable algorithms in strategies and model or database translation in adapters. Construct providers in bootstrap. Keep optional imports inside the selected adapter path. A new small protocol should express what the consumer actually calls. Use composition for wrappers and reserve base classes for shared execution with invariant steps.

Split by independent reasons to change. Check whether a fake can exercise the use case without an application server or model. Run `make test-architecture`, the affected contract tests and `make check`. Update the dependency diagram when ownership changes.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Describe module ownership, class responsibilities and behavioral guarantees. Type every named function, including private helpers and tests. Preserve lazy imports and run strict mypy with make typecheck.
