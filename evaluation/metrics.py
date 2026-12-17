import math


def metrics(ids, truth, k):
    if k < 1 or not truth:
        raise ValueError("Need positive k and at least one relevant passage")
    gains = [int(x in truth) for x in ids[:k]]
    dcg = sum(g / math.log2(i + 2) for i, g in enumerate(gains))
    ideal = sum(1 / math.log2(i + 2) for i in range(min(len(truth), k)))
    return dict(
        recall=sum(gains) / len(truth),
        precision=sum(gains) / k,
        mrr=1 / (1 + gains.index(1)) if any(gains) else 0,
        ndcg=dcg / ideal,
    )
