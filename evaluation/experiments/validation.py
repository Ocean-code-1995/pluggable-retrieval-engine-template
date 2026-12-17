"""Validate saved rankings before combining independent worker outputs."""


def check_rankings(rankings, queries, suite, by_key):
    expected = {s for exp in suite.experiments for s in exp.sources}
    if not expected.issubset(rankings):
        raise ValueError("Missing signal")
    for lists in rankings.values():
        if len(lists) != len(queries) or any(
            len(keys) > suite.depth
            or len(set(keys)) != len(keys)
            or not set(keys) <= by_key.keys()
            for keys in lists
        ):
            raise ValueError("Invalid cached rankings")


def check_worker(result, fingerprint, depth):
    if result["dataset"] != fingerprint:
        raise ValueError("Mismatched corpus or query revisions")
    if result["depth"] != depth:
        raise ValueError("Mismatched candidate depth")
