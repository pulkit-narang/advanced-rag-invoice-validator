# File Guide

| File | Responsibility |
|---|---|
| `README.md` | Setup, API usage, architecture and limitations. |
| `FILE_GUIDE.md` | This file: module-by-module intent. |
| `requirements.txt` | Python packages. |
| `.env.example` | Environment-variable template; copy to `.env`. |
| `.gitignore` | Excludes secrets, local DB, uploads, caches and virtualenv. |
| `pytest.ini` | Pytest import and discovery settings. |
| `app/main.py` | FastAPI app, health endpoint and router registration. |
| `app/config.py` | Typed configuration loaded from `.env`. |
| `app/schemas.py` | Pydantic invoice, check, evidence and API response models. |
| `app/dependencies.py` | Constructs shared vector, BM25, Gemini and invoice services. |
| `app/api/routes.py` | Upload, ingest, validate and search HTTP endpoints. |
| `app/services/document_loader.py` | Extracts PDF/TXT text; attempts Tesseract OCR on empty PDF pages. |
| `app/services/chunker.py` | Splits pages into overlapping chunks and preserves metadata. |
| `app/services/embedding_service.py` | Loads sentence-transformers and generates embeddings. |
| `app/services/vector_store.py` | Persistent ChromaDB indexing and semantic search. |
| `app/services/bm25_store.py` | BM25 lexical search; rebuilt from Chroma documents on startup. |
| `app/services/retrieval_service.py` | Hybrid retrieval, RRF and optional cross-encoder reranking. |
| `app/services/gemini_service.py` | Gemini structured extraction, query expansion and grounded explanation. |
| `app/services/invoice_rules.py` | Deterministic arithmetic, required-field and PO checks. |
| `app/services/invoice_service.py` | Orchestrates ingestion and end-to-end validation. |
| `app/utils/text.py` | Text normalization and tokenization. |
| `data/sample_docs/vendor_policy.txt` | Example policy knowledge source. |
| `data/sample_docs/purchase_order.txt` | Example approved PO knowledge source. |
| `data/sample_docs/sample_invoice.txt` | Sample invoice for demo validation. |
| `tests/test_rrf.py` | Tests reciprocal-rank fusion. |
| `tests/test_invoice_rules.py` | Tests deterministic validation and decisions. |
| `storage/chroma/` | Runtime persistent vector index (generated). |
| `uploads/` | Temporary upload location (generated). |

## Request flow
`POST /api/v1/invoices/validate` → route → InvoiceService → PDF/TXT extraction → Gemini JSON extraction → query expansion → Chroma + BM25 → RRF → reranker → deterministic rules → Gemini explanation grounded in retrieved evidence → API response.

## Why hybrid retrieval?
Vector search finds semantic matches; BM25 is strong for exact identifiers, PO numbers, clause labels and tax codes. RRF fuses rankings without comparing incompatible raw scores. Reranking then spends more compute on a smaller candidate set.

## Decisions
`APPROVED` means all configured checks pass. `REJECTED` means a hard arithmetic or PO-limit rule fails. `MANUAL_REVIEW` means required data/evidence is missing or uncertain. These are sample business rules and must be adapted to an actual finance policy.
