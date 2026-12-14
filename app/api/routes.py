from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from app.config import settings
from app.dependencies import get_services
from app.schemas import Evidence, SearchResponse

router = APIRouter()

async def save_upload(file: UploadFile) -> Path:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".txt"}:
        raise HTTPException(400, "Only PDF and TXT are accepted.")
    content = await file.read()
    if not content:
        raise HTTPException(400, "Empty upload.")
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(413, "Maximum upload size is 15 MB.")
    path = Path(settings.upload_dir) / f"{uuid4().hex}{suffix}"
    path.write_bytes(content)
    return path

@router.post("/knowledge/ingest")
async def ingest(files: list[UploadFile] = File(...), doc_type: str = Query("reference")):
    service, results = get_services(), []
    for file in files:
        path = await save_upload(file)
        try:
            results.append({"filename": file.filename,
                            "chunks_indexed": service.ingest_file(str(path), doc_type)})
        except Exception as exc:
            raise HTTPException(400, str(exc)) from exc
        finally:
            path.unlink(missing_ok=True)
    return {"ingested": results}

@router.post("/invoices/validate")
async def validate(file: UploadFile = File(...)):
    service, path = get_services(), await save_upload(file)
    try:
        return service.validate(str(path))
    except Exception as exc:
        raise HTTPException(422, str(exc)) from exc
    finally:
        path.unlink(missing_ok=True)

@router.get("/rag/search", response_model=SearchResponse)
def search(q: str, limit: int = Query(5, ge=1, le=20)):
    service = get_services()
    rows, _ = service.retriever.search(q, limit)
    evidence = [Evidence(source=x["metadata"].get("source", "unknown"),
        page=x["metadata"].get("page"), text=x["text"],
        score=x.get("rerank_score", x.get("rrf_score", x.get("score")))) for x in rows]
    return SearchResponse(query=q, results=evidence)
