import math
import re
from collections import Counter
from statistics import mean
from time import perf_counter

from retrieval_engine.domain.retrieval.scoring import matches


def words(text):
    return Counter(re.findall(r"\w+", text.casefold()))


def baseline(data, queries, depth):
    start = perf_counter()
    docs = [words(c.content) for c in data]
    df = Counter(w for d in docs for w in d)
    avg = mean(d.total() for d in docs)
    index_seconds = perf_counter() - start
    timings = []
    rankings = []
    for q in queries:
        t = perf_counter()
        idf = {
            w: math.log1p((len(data) - df[w] + 0.5) / (df[w] + 0.5))
            for w in words(q["text"])
        }
        pairs = []
        for c, d in zip(data, docs, strict=True):
            if matches(c, ("*",), q["filters"]):
                norm = 1.2 * (0.25 + 0.75 * d.total() / avg)
                score = sum(
                    weight * d[w] * 2.2 / (d[w] + norm)
                    for w, weight in idf.items()
                    if w in d
                )
                if score > 0:
                    pairs.append((-score, c.key))
        rankings.append([key for _, key in sorted(pairs)[:depth]])
        timings.append(1000 * (perf_counter() - t))
    return dict(index_seconds=index_seconds, timings_ms=timings, rankings=rankings)
