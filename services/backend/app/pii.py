"""
PII redaction pipeline (NFR-4).
Strips identifiable content before storing community reports.
"""
import re
from typing import Tuple

_PATTERNS: list[Tuple[re.Pattern, str]] = [
    # E-mail addresses
    (re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"), "[EMAIL]"),
    # Dutch mobile / landline (+31... or 06...)
    (re.compile(r"\b(?:\+31|0031|0)[0-9\s\-]{8,12}\b"), "[PHONE]"),
    # Generic international phone  +XX XXXXXXXXXX
    (re.compile(r"\+\d{1,3}[\s\-]?\d{4,14}\b"), "[PHONE]"),
    # BSN (Dutch citizen service number) — 9 consecutive digits
    (re.compile(r"\b\d{9}\b"), "[ID_NUMBER]"),
    # Payment card numbers (16 digits, optionally grouped)
    (re.compile(r"\b(?:\d{4}[\s\-]?){3}\d{4}\b"), "[CARD_NUMBER]"),
    # IBAN (NL-format and generic)
    (re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{4}\d{7,}\b"), "[IBAN]"),
]


def redact_pii(text: str) -> Tuple[str, bool]:
    """
    Return (redacted_text, was_redacted).
    Applies patterns in order; first match per token wins.
    """
    original = text
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text, text != original
