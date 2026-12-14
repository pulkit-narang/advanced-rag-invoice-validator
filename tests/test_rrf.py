from app.services.retrieval_service import reciprocal_rank_fusion

def row(key):
    return {"text": key, "metadata": {"chunk_id": key, "source": "test"}}

def test_rrf_rewards_consensus():
    results = reciprocal_rank_fusion([[row("a"), row("b")], [row("b"), row("c")]])
    scores = {x["metadata"]["chunk_id"]: x["rrf_score"] for x in results}
    assert scores["b"] > scores["c"]
