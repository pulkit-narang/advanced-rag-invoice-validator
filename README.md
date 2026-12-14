# Invoice Validator

A compact FastAPI project demonstrating PDF/TXT ingestion, OCR fallback, Gemini structured extraction, Chroma vector search, BM25 keyword search, Reciprocal Rank Fusion (RRF), optional cross-encoder reranking, deterministic validation, and evidence-backed decisions.



Open http://127.0.0.1:8000/docs.
POST http://127.0.0.1:8000/api/v1/knowledge/ingest
POST http://127.0.0.1:8000/api/v1/invoices/validate 
## Pipeline
1. PyMuPDF text extraction; Tesseract OCR fallback for scanned PDF pages.
2. Overlapping chunks with source/page metadata.
3. Local sentence-transformer embeddings persisted in ChromaDB.
4. BM25 lexical retrieval + vector semantic retrieval.
5. RRF merges rankings; optional CrossEncoder reranks candidates.
6. Gemini extracts structured invoice fields and generates constrained explanations.
7. Python rules validate arithmetic, required fields, PO reference and PO amount.

Gemini model availability/free quotas vary by account. Change `GEMINI_MODEL` in `.env` to a model currently available in Google AI Studio. Never commit `.env` or real invoices. This is a demonstration, not a production financial control; add authentication, tenant isolation, audit logs, malware scanning, human approval and privacy controls before production.
