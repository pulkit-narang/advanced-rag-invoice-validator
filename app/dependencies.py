from functools import lru_cache
from app.services.vector_store import VectorStore
from app.services.bm25_store import BM25Store
from app.services.gemini_service import GeminiService
from app.services.invoice_service import InvoiceService

@lru_cache(maxsize=1)
def get_services():
    vector, bm25 = VectorStore(), BM25Store()
    bm25.rebuild(vector.all_documents())
    return InvoiceService(vector, bm25, GeminiService())
