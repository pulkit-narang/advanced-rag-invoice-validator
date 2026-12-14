import chromadb
from app.config import settings
from app.services.embedding_service import embed_texts, embed_query

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.chroma_path)
        self.collection = self.client.get_or_create_collection(
            "invoice_knowledge", metadata={"hnsw:space": "cosine"})

    def add_chunks(self, chunks: list[dict]) -> int:
        if not chunks:
            return 0
        self.collection.upsert(
            ids=[x["metadata"]["chunk_id"] for x in chunks],
            documents=[x["text"] for x in chunks],
            metadatas=[x["metadata"] for x in chunks],
            embeddings=embed_texts([x["text"] for x in chunks]))
        return len(chunks)

    def search(self, query: str, limit: int = 10) -> list[dict]:
        count = self.collection.count()
        if not count:
            return []
        result = self.collection.query(query_embeddings=[embed_query(query)],
            n_results=min(limit, count), include=["documents", "metadatas", "distances"])
        return [{"text": d, "metadata": result["metadatas"][0][i],
                 "score": 1 - float(result["distances"][0][i])}
                for i, d in enumerate(result["documents"][0])]

    def all_documents(self) -> list[dict]:
        result = self.collection.get(include=["documents", "metadatas"])
        return [{"text": d, "metadata": m} for d, m in
                zip(result.get("documents") or [], result.get("metadatas") or [])]
