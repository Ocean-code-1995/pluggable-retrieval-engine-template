# Contributing

Follow the [Python coding standards](docs/development/python-coding-standards.md) for all Python changes. Use Python 3.12. Run `make setup` once and after lockfile changes. Use `make help` for the complete target list.

| Command | Purpose |
|---|---|
| `make theory-check` | Run the [handbook](docs/theory/README.md) examples and verify scoring, local links and illustrations |
| `make theory-figures` | Regenerate the handbook diagrams after changing figure sources or benchmark results |
| `make typing-report` | Show Python documentation and signature coverage |
| `make docstrings-check` | Require documented modules, classes, functions and fully annotated signatures |
| `make typecheck` | Run strict mypy across production packages, scripts, examples, evaluation and tests |
| `make check` | Run lint, formatting, documentation coverage and strict type checking |
| `make format` | Apply formatting |
| `make test` | Run all tests including live loopback MCP clients |
| `make ci` | Run static checks, all tests, read-only schema comparison and the synthetic benchmark |
| `make schemas` | Regenerate schemas for review. Review obsolete files separately before removal. |
| `make build` | Build both wheels and source archives |
| `make clean` | Clear tool and bytecode caches while retaining environments, indexes, model weights and release artifacts |

GitHub Actions also checks package installation, Docker builds and Qdrant restarts. Add new targets to the appropriate file under `make/`. Use a `##@` category, a `.PHONY` declaration and a trailing `##` description for automatic help. Keep implementation logic in the Python commands.

### Without Make

Run `uv sync --locked --group examples --extra api --extra sdk --extra mcp --extra hosted --extra qdrant` and activate .venv. Run `ruff check .`, `ruff format --check .`, `mypy .`, `python scripts/python_coverage.py --check`, `pytest -q` and `python evaluation/benchmark.py`. Regenerate wire schemas with `python scripts/export_schemas.py` and review the diff. Build with `uv build --all-packages`.

Follow the [review checklist](#review-checklist). Use synthetic fixtures, exercise failure paths and verify the installed package outside the workspace. Review all licenses and deployment settings before distribution.

## Reference datasets

Follow [the dataset convention](docs/tutorials/creating-a-dataset.md). Use `make dataset-validate` before committing a reference dataset. Review questions against the original documents before changing expected outputs. Keep reusable processors independent of retrieval providers and store local data under the ignored data/ directory.

## Review checklist

- Keep one responsibility per module. Check the [dependency rules](docs/architecture/overview.md#dependency-rules) before introducing an import.
- Isolate optional providers and inject dependencies through the bootstrap layer. Exercise new strategies with fakes.
- Validate source scope, filters, revisions, stable IDs and failure behavior across each affected interface.
- Update examples, contract schemas, tests and documentation together. Run `make ci` and `make dataset-validate`.
- Inspect the distribution for credentials, private data, machine-specific paths, caches and model files. Verify a clean setup before publishing.

## Git and agent workflows

Run `make setup` then `make hooks-install` once per Git checkout. Hooks use the default .venv. Run `make pre-commit` for staged secrets, whitespace, lint and formatting. The commit-msg hook validates the first line. Run `make pre-push` for type, unit, architecture, contract, schema and skill checks. Use `make secret-scan` to include untracked, non-ignored files. The scanner checks current files, not historical commits.

Follow the [branch guide](docs/development/branching.md), [commit conventions](docs/development/commit-conventions.md), [engineering conventions](docs/development/coding-standards.md) and [writing guide](docs/development/documentation-guidelines.md). See the [skill catalog](AGENTS.md#project-skills). Edit canonical skills in `.agents/skills/`. Run `make sync-skills` to refresh Claude copies, then `make check-skills`. Remove obsolete generated files explicitly after reviewing them.
