from app.config import settings

def chunk_pages(pages: list[dict], source: str, doc_type: str) -> list[dict]:
    size, overlap = settings.chunk_size, settings.chunk_overlap
    if overlap >= size:
        raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
    output = []
    for page in pages:
        start, text = 0, page["text"]
        while start < len(text):
            end = min(start + size, len(text))
            piece = text[start:end].strip()
            if piece:
                output.append({"text": piece, "metadata": {
                    "source": source, "doc_type": doc_type, "page": int(page.get("page", 1)),
                    "chunk_id": f"{source}:{page.get('page', 1)}:{start}"}})
            if end == len(text):
                break
            start = end - overlap
    return output
