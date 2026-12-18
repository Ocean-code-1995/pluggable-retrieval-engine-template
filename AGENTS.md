# Repository conventions

Follow the [Python coding standards](docs/development/python-coding-standards.md). Document every substantive module, class and named function, including private helpers and tests. Annotate parameters and results and run `make check`.

Follow the [architecture rules](docs/architecture/overview.md#dependency-rules) and [contributor checks](CONTRIBUTING.md). Keep provider imports optional and scoped to their adapters. Update tests, schemas and documentation together. Use synthetic data only. Keep credentials and downloaded models outside the repository.

Keep Word parsing and dataset tooling outside the runtime packages. For reference dataset changes, verify the source, prepared files and relevance judgments together with `make dataset-validate`. Keep private datasets under the ignored data/ directory.

## Project skills

Read the relevant canonical skill before working in its area. Use multiple skills for changes crossing boundaries. Keep unrelated work intact. Publishing actions require user authorization.

- [commit-messages](.agents/skills/commit-messages/SKILL.md) — Draft or check commit subjects and PR titles from the relevant Git diff.
- [branch-governance](.agents/skills/branch-governance/SKILL.md) — Choose working branches, PR destinations and merge checks for this single-main template.
- [repo-architecture](.agents/skills/repo-architecture/SKILL.md) — Place modules and review Python design, dependency boundaries or refactors in the engine and contracts.
- [repository-automation](.agents/skills/repository-automation/SKILL.md) — Add or revise Make targets, hooks, workflow jobs, developer scripts or generated skill copies.
- [documentation-writing](.agents/skills/documentation-writing/SKILL.md) — Write how-to guides, API references, theory chapters and architecture explanations for this template.
- [feature-planning](.agents/skills/feature-planning/SKILL.md) — Plan substantial features, interface changes, migrations or cross-layer work and track acceptance criteria.
- [agent-tool-design](.agents/skills/agent-tool-design/SKILL.md) — Design or change read-only MCP tools, Python knowledge tools, evidence schemas and discovery.
- [excalidraw-diagram](.agents/skills/excalidraw-diagram/SKILL.md) — Create or edit editable Excalidraw scenes and PNG previews for architectures, workflows or retrieval concepts.
- [retrieval-engineering](.agents/skills/retrieval-engineering/SKILL.md) — Change scoring, candidate selection, hybrid ranking, filtering or reranking behavior.
- [embedding-integration](.agents/skills/embedding-integration/SKILL.md) — Integrate or change an encoder, model revision, embedding runtime or vector schema.
- [data-contracts](.agents/skills/data-contracts/SKILL.md) — Design ingestion connectors, versioned Pydantic wire models, JSON schemas and evidence contracts.
- [retrieval-evaluation](.agents/skills/retrieval-evaluation/SKILL.md) — Plan, run and interpret synthetic retrieval experiments, performance comparisons and regression checks.

Use `make sync-skills` after canonical edits, then `make check-skills`. Claude copies are generated. See the [branch guide](docs/development/branching.md) and [contributor checks](CONTRIBUTING.md).
