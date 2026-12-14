from app.schemas import InvoiceData
from app.services.invoice_rules import validate_invoice, decide

def test_mismatch_rejected():
    invoice = InvoiceData(invoice_number="I1", vendor_name="Acme",
        subtotal=100, tax_amount=18, total_amount=125, po_number="P1")
    assert decide(validate_invoice(invoice, [])) == "REJECTED"

def test_missing_data_manual_review():
    assert decide(validate_invoice(InvoiceData(total_amount=10), [])) == "MANUAL_REVIEW"

def test_valid_invoice_approved_with_po_evidence():
    invoice = InvoiceData(invoice_number="I2", vendor_name="Acme",
        subtotal=100, tax_amount=18, total_amount=118, po_number="PO-2")
    evidence = [{"text": "PO-2 Approved amount: INR 150.00",
                 "metadata": {"source": "po.txt", "page": 1}}]
    assert decide(validate_invoice(invoice, evidence)) == "APPROVED"
