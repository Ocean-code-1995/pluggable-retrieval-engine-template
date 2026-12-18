"""Check search quality on the frozen synthetic reference corpus."""

from evaluation.benchmark import run


async def test_local_baseline() -> None:
    """Guard the offline retrieval baseline against ranking regressions."""
    data = await run("configurations/local.yaml", dataset="northstar")
    assert data["queries"] == 40
    assert data["quality"]["recall"] >= 27 / 37
    assert data["quality"]["mrr"] >= 25 / 37
