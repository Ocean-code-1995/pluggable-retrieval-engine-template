"""Adapt FlagEmbedding inference to the engine's named vector format."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from FlagEmbedding import BGEM3FlagModel
from huggingface_hub import snapshot_download

from ....domain.embeddings.specification import Vector

if TYPE_CHECKING:
    from retrieval_engine.config.embeddings.embedded import Embedded


class BGE:
    """Produce BGE-M3 representations from one local model invocation."""

    def __init__(self, s: Embedded) -> None:
        """Resolve the pinned snapshot or local weights and initialize BGE-M3."""
        self.s = s
        path = (
            s.model
            if Path(s.model).is_dir()
            else snapshot_download(
                s.model,
                revision=s.revision,
                allow_patterns=[
                    "config.json",
                    "pytorch_model.bin",
                    "*linear.pt",
                    "tokenizer*.json",
                    "special_tokens_map.json",
                    "sentencepiece.bpe.model",
                ],
            )
        )
        self.model = BGEM3FlagModel(
            path,
            use_fp16=s.precision == "float16",
            devices=None if s.device == "auto" else s.device,
        )

    def run(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Check token limits and extract only the requested BGE signals."""
        if any(
            len(ids) > self.s.max_tokens
            for ids in self.model.tokenizer(texts, truncation=False)["input_ids"]
        ):
            raise ValueError("token_limit_exceeded")
        modes = self.s.representations
        result = self.model.encode(
            texts,
            max_length=self.s.max_tokens,
            batch_size=self.s.batch_size,
            return_dense="dense" in modes,
            return_sparse="sparse" in modes,
            return_colbert_vecs="multivector" in modes,
        )
        keys = {
            "dense": "dense_vecs",
            "sparse": "lexical_weights",
            "multivector": "colbert_vecs",
        }
        return [{k: result[keys[k]][i] for k in modes} for i in range(len(texts))]
