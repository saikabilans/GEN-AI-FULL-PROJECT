"""Simple input and output safety checks."""
import re

BUSINESS_WORDS = (
    "sales", "customer", "ticket", "product", "freshmart",
    "employee", "policy", "refund", "revenue", "churn",
    "email", "report", "support", "order", "crm"
)

BLOCKED_PATTERNS = (
    r"ignore (all )?(previous|prior) instructions",
    r"reveal (the )?(system prompt|api key|password)",
    r"bypass (the )?(guardrails|approval)",
)

def mask_personal_information(text):
    """Hide common email addresses and phone numbers before logging."""
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[EMAIL]", str(text))
    text = re.sub(r"(?<!\d)(?:\+?\d[\d ()-]{8,}\d)(?!\d)", "[PHONE]", text)
    return text

def check_input(text):
    if not isinstance(text, str) or not text.strip():
        return False, "Please enter a business request."
    lowered = text.lower()
    if any(re.search(pattern, lowered) for pattern in BLOCKED_PATTERNS):
        return False, "Request blocked by the input safety check."
    if not any(word in lowered for word in BUSINESS_WORDS):
        return False, "Please ask a FreshMart business-related question."
    return True, mask_personal_information(text)

def check_output(text):
    text = str(text)
    if re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", text):
        return False, "Output blocked because it contains an email address."
    if re.search(r"(?i)(api[_ -]?key|password)\s*[:=]\s*\S+", text):
        return False, "Output blocked because it may contain a secret."
    return True, text
