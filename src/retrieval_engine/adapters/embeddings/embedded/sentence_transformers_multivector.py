"""Adapt the pinned VAGO model to query and document token embeddings."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from sentence_transformers import MultiVectorEncoder

from ....domain.embeddings.specification import Vector

if TYPE_CHECKING:
    from retrieval_engine.config.embeddings.embedded import Embedded


class Vago:
    """Produce token embeddings for VAGO late-interaction retrieval."""

    def __init__(self, s: Embedded) -> None:
        """Require a pinned revision before loading the token encoder."""
        if not re.fullmatch("[a-f0-9]{40}", s.revision):
            raise ValueError("pin_reviewed_commit")
        self.s = s
        self.model = MultiVectorEncoder(
            s.model,
            revision=s.revision,
            trust_remote_code=s.trust_remote_code,
            device=None if s.device == "auto" else s.device,
        )

    def run(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Enforce the tokenizer limit and preserve each passage's token matrix."""
        prefix = "[Q] " if query else "[D] "
        ids = self.model.tokenizer([prefix + x for x in texts], truncation=False)[
            "input_ids"
        ]
        if any(len(v) > min(self.s.max_tokens, 32 if query else 512) for v in ids):
            raise ValueError("token_limit_exceeded")
        fn = self.model.encode_query if query else self.model.encode_document
        return [
            {"multivector": v.tolist()} for v in fn(texts, batch_size=self.s.batch_size)
        ]
