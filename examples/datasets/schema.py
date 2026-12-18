"""Dataset conventions are independent of the production wire format."""

import re
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Record(BaseModel):
    """Reject unexpected fields in reference dataset records."""

    model_config = ConfigDict(extra="forbid", strict=True)


class Files(Record):
    """Map Word source filenames to their declared languages."""

    directory: Literal["documents"]
    format: Literal["docx"]
    files: dict[str, str] = Field(min_length=1)


class Processed(Record):
    """Locate document and passage exports relative to the dataset root."""

    documents: Literal["processed/documents.json"]
    chunks: Literal["processed/chunks.json"]
    chunks_jsonl: Literal["processed/chunks.jsonl"]


class Processing(Record):
    """Define the paragraph processing policy shared by all source files."""

    strategy: Literal["paragraph"]
    version: str
    max_tokens: int = Field(gt=0)
    tokenizer: Literal["unicode-words-v1"]
    overlap: Literal[0]


class Evaluation(Record):
    """Locate the questions and passage relevance judgments."""

    queries: Literal["evaluation/queries.json"]
    relevance: Literal["evaluation/relevance.json"]


class Manifest(Record):
    """Bind source inventory, preparation settings and evaluation artifacts."""

    name: str = Field(pattern=r"^[a-z][a-z0-9_-]*$")
    version: str = Field(min_length=1)
    organization: str = Field(min_length=1)
    description: str
    synthetic: bool
    languages: list[str]
    contract_version: Literal["1.0"]
    documents: Files
    processed: Processed
    preprocessing: Processing
    evaluation: Evaluation

    @model_validator(mode="after")
    def check_sources(self) -> Self:
        """Validate source filenames and membership in the declared languages."""
        for file, lang in self.documents.files.items():
            if (
                not re.fullmatch(r"[a-z0-9][a-z0-9_-]*\.docx", file)
                or lang not in self.languages
            ):
                raise ValueError(f"Invalid source or language for {file}")
        return self


def load(root: Path) -> Manifest:
    """Load the manifest and verify that it names the containing directory."""
    manifest = Manifest.model_validate_json((root / "manifest.json").read_bytes())
    if manifest.name != root.name:
        raise ValueError("Manifest name must match directory")
    return manifest


def resolve(name: str) -> Path:
    """Resolve a safe dataset name to a public or private dataset directory."""
    if not re.fullmatch("[a-z][a-z0-9_-]*", name):
        raise ValueError("Invalid dataset name")
    public = Path("examples/datasets") / name
    return public if public.is_dir() else Path("data/datasets") / name


if __name__ == "__main__":
    import sys

    root = resolve(sys.argv[1])
    print(root / load(root).processed.chunks_jsonl)
