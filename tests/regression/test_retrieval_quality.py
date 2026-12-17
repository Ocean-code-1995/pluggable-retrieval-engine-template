from evaluation.benchmark import run


async def test_local_baseline():
    data = await run("configurations/local.yaml", dataset="northstar")
    assert data["queries"] == 40
    assert data["quality"]["recall"] >= 27 / 37
    assert data["quality"]["mrr"] >= 25 / 37
