from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="Advanced RAG Invoice Validator", version="1.0.0",
              description="Invoice extraction, hybrid RAG and evidence-backed validation.")
app.include_router(router, prefix="/api/v1")

@app.get("/health")
def health():
    return {"status": "ok", "service": "invoice-validator"}
