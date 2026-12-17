from dataclasses import dataclass

type Vector = list[float] | dict[int, float] | list[list[float]]


@dataclass(frozen=True)
class EmbeddingSpec:
    model: str
    revision: str
    dimension: int
    representations: tuple[str, ...]
    max_tokens: int
    tokenizer: str
    precision: str
    encoding: str = "1"

    def dimension_for(self, mode):
        return self.dimension


@dataclass(frozen=True)
class CompositeSpec:
    components: tuple[EmbeddingSpec, ...]

    @property
    def representations(self):
        return tuple(m for c in self.components for m in c.representations)

    def dimension_for(self, mode):
        return next(c.dimension for c in self.components if mode in c.representations)
