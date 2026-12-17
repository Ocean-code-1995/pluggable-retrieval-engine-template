from dataclasses import dataclass, field


@dataclass(frozen=True)
class RetrievalQuery:
    text: str
    top_k: int = 5
    filters: dict = field(default_factory=dict)
    sources: tuple[str, ...] = ("*",)

    def __post_init__(self):
        if not self.text.strip() or self.top_k < 1:
            raise ValueError("invalid_query")
