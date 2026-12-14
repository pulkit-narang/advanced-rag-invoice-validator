from typing import Literal, Optional
from pydantic import BaseModel, Field

class LineItem(BaseModel):
    description: str = ""
    quantity: float = 0
    unit_price: float = 0
    amount: float = 0

class InvoiceData(BaseModel):
    invoice_number: Optional[str] = None
    vendor_name: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    currency: Optional[str] = "INR"
    po_number: Optional[str] = None
    subtotal: Optional[float] = None
    tax_amount: Optional[float] = None
    total_amount: Optional[float] = None
    line_items: list[LineItem] = Field(default_factory=list)
    extraction_notes: list[str] = Field(default_factory=list)

class RuleCheck(BaseModel):
    name: str
    passed: bool
    severity: Literal["ERROR", "WARNING", "INFO"]
    message: str

class Evidence(BaseModel):
    source: str
    page: Optional[int] = None
    text: str
    score: Optional[float] = None

class SearchResponse(BaseModel):
    query: str
    results: list[Evidence] = Field(default_factory=list)

class ValidationResponse(BaseModel):
    decision: Literal["APPROVED", "REJECTED", "MANUAL_REVIEW"]
    invoice: InvoiceData
    checks: list[RuleCheck]
    evidence: list[Evidence]
    explanation: str
    retrieval_debug: dict = Field(default_factory=dict)
