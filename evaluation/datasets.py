"""Check the reference files before measuring any model."""

from collections.abc import Callable, Sequence
from pathlib import Path

from pydantic import Field, TypeAdapter
from retrieval_contracts.v1 import ChunkV1, DocumentV1

from examples.datasets.schema import Record, load
from examples.datasets.schema import resolve as resolve


class Question(Record):
    """Describe a reference question, its answerability and filter constraints."""

    query_id: str = Field(min_length=1)
    query: str = Field(pattern=r"\S")
    expected_answer: str | None
    language: str
    category: str
    filters: dict[str, str] = Field(default_factory=dict)


def unique[T, K](items: Sequence[T], key: Callable[[T], K]) -> dict[K, T]:
    """Index nonempty records by key and reject missing or repeated identifiers."""
    result = {key(item): item for item in items}
    if not result or None in result or len(result) != len(items):
        raise ValueError("Missing or repeated identifier")
    return result


def read_dataset(
    root: Path,
) -> tuple[list[DocumentV1], list[ChunkV1], list[Question], dict[str, list[str]]]:
    """Validate source inventory, passage order, provenance and relevance judgments."""
    m = load(root)
    docs = TypeAdapter(list[DocumentV1]).validate_json(
        (root / m.processed.documents).read_bytes()
    )
    chunks = TypeAdapter(list[ChunkV1]).validate_json(
        (root / m.processed.chunks).read_bytes()
    )
    lines = (root / m.processed.chunks_jsonl).read_text(encoding="utf-8").splitlines()
    if [ChunkV1.model_validate_json(line) for line in lines] != chunks:
        raise ValueError("JSON and JSONL differ")
    parents = unique(docs, lambda doc: doc.id)
    by_id = unique(chunks, lambda row: row.id)
    if {row.document_id for row in chunks} != parents.keys():
        raise ValueError("Unknown or empty document")
    if {d.metadata.document for d in docs} != m.documents.files.keys():
        raise ValueError("Source inventory mismatch")
    positions = dict.fromkeys(parents, 0)
    for c in chunks:
        d = parents[c.document_id]
        if (
            c.source != d.source
            or c.source.connector != m.name
            or c.source.revision != m.version
            or c.metadata.document != d.metadata.document
            or d.metadata.document is None
            or c.metadata.language != m.documents.files[d.metadata.document]
        ):
            raise ValueError(f"Provenance mismatch for {c.id}")
        if c.metadata.chunk_index != positions[d.id]:
            raise ValueError(f"Unexpected position for {c.id}")
        positions[d.id] += 1
    questions = TypeAdapter(list[Question]).validate_json(
        (root / m.evaluation.queries).read_bytes()
    )
    judgments = TypeAdapter(dict[str, list[str]]).validate_json(
        (root / m.evaluation.relevance).read_bytes()
    )
    if unique(questions, lambda q: q.query_id).keys() != judgments.keys():
        raise ValueError("Missing or extra judgments")
    for q in questions:
        ids = judgments[q.query_id]
        if (
            bool(ids) != (q.expected_answer is not None)
            or len(set(ids)) != len(ids)
            or set(ids) - by_id.keys()
        ):
            raise ValueError(f"Invalid relevance for {q.query_id}")
        for key in ids:
            metadata = by_id[key].metadata.model_dump()
            if any(metadata.get(k) != v for k, v in q.filters.items()):
                raise ValueError("Filtered out relevant chunk")
    return docs, chunks, questions, judgments


if __name__ == "__main__":
    import sys

    root = resolve(sys.argv[1])
    docs, chunks, questions, _ = read_dataset(root)
    from examples.preprocessing.export_chunks import process

    if process(root) != (docs, chunks):
        raise ValueError("Reprocess changed Word sources")
    print(
        f"Validated {len(docs)} documents, {len(chunks)} chunks and {len(questions)} questions"
    )
