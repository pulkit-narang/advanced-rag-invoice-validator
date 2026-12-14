from rank_bm25 import BM25Okapi
from app.utils.text import tokenize

class BM25Store:
    def __init__(self):
        self.documents, self.index = [], None

    def rebuild(self, documents: list[dict]):
        self.documents = documents
        corpus = [tokenize(x["text"]) for x in documents]
        self.index = BM25Okapi(corpus) if corpus else None

    def search(self, query: str, limit: int = 10) -> list[dict]:
        if self.index is None:
            return []
        scores = self.index.get_scores(tokenize(query))
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
        return [{**self.documents[i], "score": float(score)}
                for i, score in ranked[:limit] if score > 0]
