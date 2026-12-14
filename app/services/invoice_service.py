from pathlib import Path
from app.config import settings
from app.schemas import Evidence, ValidationResponse
from app.services.document_loader import load_document
from app.services.chunker import chunk_pages
from app.services.retrieval_service import RetrievalService, reciprocal_rank_fusion
from app.services.invoice_rules import validate_invoice, decide

class InvoiceService:
    def __init__(self, vector_store, bm25, gemini):
        self.vector_store, self.bm25, self.gemini = vector_store, bm25, gemini
        self.retriever = RetrievalService(vector_store, bm25)

    def ingest_file(self, path: str, doc_type: str) -> int:
        chunks = chunk_pages(load_document(path), Path(path).name, doc_type)
        count = self.vector_store.add_chunks(chunks)
        self.retriever.rebuild_bm25()
        return count

    def validate(self, path: str) -> ValidationResponse:
        text = "\n".join(x["text"] for x in load_document(path))
        invoice = self.gemini.extract_invoice(text)
        query = (f"Vendor {invoice.vendor_name}; invoice {invoice.invoice_number}; "
                 f"PO {invoice.po_number}; total {invoice.total_amount}. Find policy and PO evidence.")
        expansions = self.gemini.expand_query(query)
        original, debug = self.retriever.search(query)
        runs = [original]
        for q in expansions:
            rows, _ = self.retriever.search(q)
            runs.append(rows)
        fused = reciprocal_rank_fusion(runs, settings.rrf_k)
        evidence_rows = fused[:settings.final_context_chunks]
        checks = validate_invoice(invoice, evidence_rows)
        decision = decide(checks)
        explanation = self.gemini.explain(invoice, [x.model_dump() for x in checks],
                                          evidence_rows, decision)
        evidence = [Evidence(source=x["metadata"].get("source", "unknown"),
            page=x["metadata"].get("page"), text=x["text"],
            score=x.get("rerank_score", x.get("rrf_score", x.get("score"))))
            for x in evidence_rows]
        debug["query_expansions"] = len(expansions)
        debug["evidence_count"] = len(evidence)
        return ValidationResponse(decision=decision, invoice=invoice, checks=checks,
            evidence=evidence, explanation=explanation, retrieval_debug=debug)
