"""Describe the embedding spaces that determine index compatibility."""

from dataclasses import dataclass

type DenseVector = list[float]
type SparseVector = dict[int, float]
type MultiVector = list[DenseVector]
type Vector = DenseVector | SparseVector | MultiVector


@dataclass(frozen=True)
class EmbeddingSpec:
    """Record the model revision, tokenizer and representations of one encoder."""

    model: str
    revision: str
    dimension: int
    representations: tuple[str, ...]
    max_tokens: int
    tokenizer: str
    precision: str
    encoding: str = "1"

    def dimension_for(self, mode: str) -> int:
        """Return the dimension shared by this model's representations."""
        return self.dimension


@dataclass(frozen=True)
class CompositeSpec:
    """Group the embedding spaces used by a multi-model retrieval pipeline."""

    components: tuple[EmbeddingSpec, ...]

    @property
    def representations(self) -> tuple[str, ...]:
        """Flatten modes in component order for consistent fusion weights."""
        return tuple(m for c in self.components for m in c.representations)

    def dimension_for(self, mode: str) -> int:
        """Look up the dimension of the component that owns this mode."""
        return next(c.dimension for c in self.components if mode in c.representations)
