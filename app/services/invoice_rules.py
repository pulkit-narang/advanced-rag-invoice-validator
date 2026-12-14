import re
from app.schemas import RuleCheck

def validate_invoice(invoice, evidence: list[dict]) -> list[RuleCheck]:
    checks = []
    required = {"invoice_number": invoice.invoice_number, "vendor_name": invoice.vendor_name,
                "total_amount": invoice.total_amount}
    missing = [k for k, v in required.items() if v is None or v == ""]
    checks.append(RuleCheck(name="required_fields", passed=not missing,
        severity="WARNING" if missing else "INFO",
        message=("Missing: " + ", ".join(missing)) if missing else "Required fields present."))
    if None not in (invoice.subtotal, invoice.tax_amount, invoice.total_amount):
        expected = invoice.subtotal + invoice.tax_amount
        passed = abs(expected - invoice.total_amount) <= 0.02
        checks.append(RuleCheck(name="subtotal_plus_tax_equals_total", passed=passed,
            severity="INFO" if passed else "ERROR",
            message=f"Subtotal + tax = {expected:.2f}; total = {invoice.total_amount:.2f}."))
    else:
        checks.append(RuleCheck(name="subtotal_plus_tax_equals_total", passed=False,
            severity="WARNING", message="Cannot verify arithmetic; one or more amounts are missing."))
    if invoice.line_items and invoice.subtotal is not None:
        amount = sum(x.amount for x in invoice.line_items)
        passed = abs(amount - invoice.subtotal) <= 0.02
        checks.append(RuleCheck(name="line_items_sum_to_subtotal", passed=passed,
            severity="INFO" if passed else "ERROR",
            message=f"Line items = {amount:.2f}; subtotal = {invoice.subtotal:.2f}."))
    context = " ".join(x["text"] for x in evidence).lower()
    if invoice.po_number:
        found = invoice.po_number.lower() in context
        checks.append(RuleCheck(name="po_reference_found", passed=found,
            severity="INFO" if found else "WARNING",
            message=("PO reference found: " if found else "PO reference not found: ") + invoice.po_number))
    else:
        checks.append(RuleCheck(name="po_reference_found", passed=False,
            severity="WARNING", message="Invoice PO number missing."))
    amounts = []
    for row in evidence:
        amounts += [float(x.replace(",", "")) for x in re.findall(
            r"(?:PO amount|approved amount|order total)\s*[:=]\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d{1,2})?)",
            row["text"], re.I)]
    if amounts and invoice.total_amount is not None:
        ceiling = min(amounts)
        passed = invoice.total_amount <= ceiling + 0.02
        checks.append(RuleCheck(name="total_within_po_amount", passed=passed,
            severity="INFO" if passed else "ERROR",
            message=f"Invoice total {invoice.total_amount:.2f}; PO limit {ceiling:.2f}."))
    return checks

def decide(checks):
    if any(not x.passed and x.severity == "ERROR" for x in checks):
        return "REJECTED"
    if any(not x.passed for x in checks):
        return "MANUAL_REVIEW"
    return "APPROVED"
