"""Dataset conventions are independent of the production wire format."""

import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Files(Record):
    directory: Literal["documents"]
    format: Literal["docx"]
    files: dict[str, str] = Field(min_length=1)


class Processed(Record):
    documents: Literal["processed/documents.json"]
    chunks: Literal["processed/chunks.json"]
    chunks_jsonl: Literal["processed/chunks.jsonl"]


class Processing(Record):
    strategy: Literal["paragraph"]
    version: str
    max_tokens: int = Field(gt=0)
    tokenizer: Literal["unicode-words-v1"]
    overlap: Literal[0]


class Evaluation(Record):
    queries: Literal["evaluation/queries.json"]
    relevance: Literal["evaluation/relevance.json"]


class Manifest(Record):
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
    def check_sources(self):
        for file, lang in self.documents.files.items():
            if (
                not re.fullmatch(r"[a-z0-9][a-z0-9_-]*\.docx", file)
                or lang not in self.languages
            ):
                raise ValueError(f"Invalid source or language for {file}")
        return self


def load(root: Path) -> Manifest:
    manifest = Manifest.model_validate_json((root / "manifest.json").read_bytes())
    if manifest.name != root.name:
        raise ValueError("Manifest name must match directory")
    return manifest


def resolve(name: str) -> Path:
    if not re.fullmatch("[a-z][a-z0-9_-]*", name):
        raise ValueError("Invalid dataset name")
    public = Path("examples/datasets") / name
    return public if public.is_dir() else Path("data/datasets") / name


if __name__ == "__main__":
    import sys

    root = resolve(sys.argv[1])
    print(root / load(root).processed.chunks_jsonl)
