# Python coding standards

A contributor opening a module should be able to identify its role, the contract it implements and what a caller can rely on. These rules cover the engine, contracts, examples, evaluation code, scripts and tests. Use Python 3.12 syntax supported by both project interpreters.

## Document the decision a reader needs to make

| Location | Describe |
|---|---|
| Module | Its job in the [architecture](../architecture/overview.md), the boundary it crosses and where related work belongs. Only empty package markers can omit this. |
| Class | The responsibility it owns, collaborators and invariants. Explain non-obvious fields, units and identity rules. |
| Protocol | The guarantees shared by implementations, including scope, ordering, missing results and failures. |
| Implementation | The specific algorithm or provider behavior, resource ownership and tradeoffs. |
| Function or method | The operation and observable effects. Include constructors, properties, private helpers, nested definitions, fixtures and tests. |
| Test | The guarantee or failure scenario it protects. |

Use PEP 257 triple-double-quoted docstrings with Google-style sections. Start with a concise sentence ending in a period. Use an imperative verb for operations. Separate longer explanations from the summary with a blank line. A one-line summary is enough when the signature and name make the rest obvious.

Use `Args` for meaning, units and constraints, `Returns` or `Yields` for observable guarantees and `Raises` for errors a caller can handle. Add `Attributes`, `Notes`, `Examples` and `References` where they help. Keep types in the signature. For ranking code, state dimensions, normalization, cutoff and tie rules where relevant. Link to a worked [handbook example](../theory/README.md).

For example, this pure helper could prepare a shortlist before a second ranking pass.

```python
from collections.abc import Sequence

from retrieval_engine.domain.retrieval.result import Hit


def shortlist(hits: Sequence[Hit], limit: int) -> list[Hit]:
    """Select a bounded prefix for the reranker without changing the input.

    Args:
        hits: Candidates ordered by the first retrieval pass.
        limit: Maximum number to send for rescoring. Zero disables rescoring.

    Returns:
        A new list in the original order, possibly empty.

    Raises:
        ValueError: If the limit is negative.
    """
    if limit < 0:
        raise ValueError("negative_limit")
    return list(hits[:limit])
```

See the [retriever protocol](../../src/retrieval_engine/ports/retrieval/retriever.py), [hybrid strategies](../../src/retrieval_engine/strategies/retrieval/hybrid.py) and [Qdrant adapter](../../src/retrieval_engine/adapters/indexes/qdrant/client.py) for the corresponding boundaries in the engine.

## Type the contract

- Annotate every named function parameter and return, including positional-only and keyword-only arguments, variadics and callbacks. Omit the implicit receiver of an instance or class method. Constructors and side-effect-only functions return `None`.
- Annotate an async function with its awaited result. Use `Iterator[T]` or `AsyncIterator[T]` for generators. Use `Self` for factories returning the current class and `T | None` only when absence is valid.
- Prefer `Sequence`, `Mapping` or `Iterable` for read-only inputs. Use parameterized concrete collections for mutation and materialized results. Declare stored state where initialization leaves inference ambiguous. Let mypy infer obvious locals.
- Use small structural protocols for provider capabilities. Keep provider imports local to the selected adapter. An adapter may reference its configuration model under `TYPE_CHECKING` with postponed annotations. Runtime consumers such as FastAPI and Pydantic must be able to resolve all relevant annotations.
- Validate external records with versioned Pydantic models. Use dataclasses for internal records, `TypedDict` for fixed dictionary shapes and `Unpack` for constrained keyword options. Use `Literal` for closed choices. Keep extension identifiers open where new providers can add names.
- Use [named vector types](../../src/retrieval_engine/domain/embeddings/specification.py) at encoder boundaries. Dimensions, finite values, token budgets and representation compatibility still require runtime checks.
- Prefer `object` and narrow it. Limit `Any` to genuinely dynamic boundaries such as decoded JSON, provider options and executed example namespaces. A cast records an invariant already established elsewhere. It cannot validate data.
- Explain any unavoidable suppression next to the line and specify the exact rule or mypy error code. Missing optional packages belong in narrowly scoped mypy overrides. Avoid blanket exclusions.

## Verify the change

Run `make setup` from the repository root, then use these checks.

| Command | What it verifies |
|---|---|
| `make typing-report` | Reports missing locations and counts without importing the project. |
| `make docstrings-check` | Requires Google-style docstrings and complete signatures, including private and nested definitions. |
| `make typecheck` | Runs strict mypy across the checkout, including examples, tests and tooling. |
| `make check` | Runs lint, formatting verification, type checking and documentation coverage. |
| `make ci` | Also exercises tests, skill synchronization, schemas, the synthetic dataset and offline benchmark. |

Coverage follows Ruff's Python file discovery. Empty package markers, anonymous lambdas and methods synthesized at runtime have no authored definition to document. Reviewers assess the accuracy and usefulness of the prose. An annotation count cannot establish correctness.

Check API, MCP and schema output whenever a framework reads annotations or docstrings. Regenerate contract artifacts with `make schemas`, inspect the diff and run `make schemas-check`. Changing a field type, default or required key can affect existing clients. Verify discovery, validation failures and a successful round trip before publishing.
