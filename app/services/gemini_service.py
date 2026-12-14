import json
from google import genai
from google.genai import types
from app.config import settings
from app.schemas import InvoiceData

class GeminiService:
    def __init__(self):
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY missing. Add it to .env.")
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model = settings.gemini_model

    def generate(self, prompt: str, json_mode: bool = False) -> str:
        config = types.GenerateContentConfig(
            temperature=0.1,
            response_mime_type="application/json" if json_mode else "text/plain")
        response = self.client.models.generate_content(
            model=self.model, contents=prompt, config=config)
        return response.text or ""

    def extract_invoice(self, text: str) -> InvoiceData:
        prompt = (
            "Extract invoice fields. Do not infer missing values. Return JSON keys: "
            "invoice_number,vendor_name,invoice_date,due_date,currency,po_number,subtotal,"
            "tax_amount,total_amount,line_items,extraction_notes. line_items objects have "
            "description,quantity,unit_price,amount. Use null for unknown fields and [] for arrays.\n"
            "SOURCE:\n" + text[:24000])
        raw = self.generate(prompt, True)
        try:
            return InvoiceData.model_validate_json(raw)
        except Exception as exc:
            raise ValueError(f"Invalid structured invoice JSON: {exc}") from exc

    def expand_query(self, query: str) -> list[str]:
        try:
            raw = self.generate("Return a JSON array of up to 3 alternative retrieval queries. "
                                "Preserve identifiers exactly. Query: " + query, True)
            return [str(x) for x in json.loads(raw)[:3]]
        except Exception:
            return []

    def explain(self, invoice, checks, evidence, decision) -> str:
        snippets = [{"source": x["metadata"].get("source"),
                     "page": x["metadata"].get("page"), "text": x["text"][:800]}
                    for x in evidence]
        prompt = ("Explain the decision using ONLY the extracted invoice, rule checks and evidence. "
                  "Do not invent policy facts. Separate confirmed findings from missing evidence. "
                  "Decision: " + decision + "\nInvoice: " + invoice.model_dump_json() +
                  "\nChecks: " + json.dumps(checks) + "\nEvidence: " + json.dumps(snippets))
        return self.generate(prompt) or "No explanation generated."
