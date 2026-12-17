def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def similarity(mode, q, d):
    if mode == "sparse":
        return sum(v * d.get(k, 0) for k, v in q.items())
    if mode == "multivector":
        return sum(max(dot(x, y) for y in d) for x in q)
    return dot(q, d)


metrics = {"dense": "cosine", "sparse": "dot", "multivector": "max_sim"}


def matches(chunk, sources, filters):
    return ("*" in sources or chunk.namespace in sources) and all(
        type(chunk.metadata.get(k)) is type(v) and chunk.metadata.get(k) == v
        for k, v in filters.items()
    )
