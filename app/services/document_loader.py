from pathlib import Path
import fitz
from app.utils.text import normalize_text

def load_document(path: str | Path) -> list[dict]:
    path = Path(path)
    if path.suffix.lower() == ".txt":
        return [{"text": normalize_text(path.read_text(encoding="utf-8", errors="ignore")), "page": 1}]
    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF and TXT files are supported.")
    pages = []
    with fitz.open(path) as pdf:
        for number, page in enumerate(pdf, start=1):
            text = normalize_text(page.get_text("text"))
            if not text:
                try:
                    import pytesseract
                    from PIL import Image
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    text = normalize_text(pytesseract.image_to_string(image))
                except Exception:
                    text = ""
            if text:
                pages.append({"text": text, "page": number})
    if not pages:
        raise ValueError("No text extracted. Install Tesseract OCR for scanned PDFs.")
    return pages
