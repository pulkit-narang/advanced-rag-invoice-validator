from functools import lru_cache
from sentence_transformers import CrossEncoder
from app.config import settings

def reciprocal_rank_fusion(result_lists: list[list[dict]], k: int = 60) -> list[dict]:
    fused = {}
    for rows in result_lists:
        for rank, row in enumerate(rows, 1):
            key = row["metadata"]["chunk_id"]
            fused.setdefault(key, {**row, "rrf_score": 0.0})
            fused[key]["rrf_score"] += 1.0 / (k + rank)
    return sorted(fused.values(), key=lambda x: x["rrf_score"], reverse=True)

@lru_cache(maxsize=1)
def reranker():
    return CrossEncoder(settings.reranker_model)

class RetrievalService:
    def __init__(self, vector_store, bm25):
        self.vector_store, self.bm25 = vector_store, bm25

    def rebuild_bm25(self):
        self.bm25.rebuild(self.vector_store.all_documents())

    def search(self, query: str, limit: int | None = None):
        limit = limit or settings.retrieval_candidates
        semantic = self.vector_store.search(query, limit)
        lexical = self.bm25.search(query, limit)
        fused = reciprocal_rank_fusion([semantic, lexical], settings.rrf_k)
        debug = {"semantic_hits": len(semantic), "bm25_hits": len(lexical),
                 "rrf_candidates": len(fused), "reranked": False}
        if settings.enable_reranker and fused:
            try:
                scores = reranker().predict([(query, x["text"]) for x in fused])
                for row, score in zip(fused, scores):
                    row["rerank_score"] = float(score)
                fused.sort(key=lambda x: x["rerank_score"], reverse=True)
                debug["reranked"] = True
            except Exception as exc:
                debug["reranker_error"] = str(exc)[:200]
        return fused[:settings.final_context_chunks], debug
