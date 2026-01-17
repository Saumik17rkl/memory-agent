"""
OCR Correction Rules for Math Problems.

Purpose:
- Fix common OCR errors specific to mathematical notation
- Apply ONLY when OCR confidence is low
- Never guess — only deterministic replacements

IMPORTANT:
- These rules are applied BEFORE parsing
- These rules must be explainable and reversible
"""

from typing import Dict, List, Tuple
import re


# -------------------------------
# Rule Definitions
# -------------------------------

# Simple token-level replacements
TOKEN_REPLACEMENTS: Dict[str, str] = {
    "l": "1",
    "I": "1",
    "O": "0",
    "o": "0",
    "×": "*",
    "÷": "/",
    "−": "-",
    "–": "-",
    "modulas": "modulus",
    "squre": "square",
    "lnx": "ln x",
    "logx": "log x"
}

# Regex-based math corrections (order matters)
REGEX_RULES: List[Tuple[str, str]] = [
    # Powers
    (r"(\w)\s*\^\s*2", r"\1^2"),
    (r"(\w)\s*square", r"\1^2"),

    # Fractions
    (r"1\s*/\s*x\s*l\s*n\s*x", r"1/(x ln x)"),
    (r"1\s*/\s*x\s*ln\s*x", r"1/(x ln x)"),

    # Roots
    (r"square\s*root\s*of\s*(\w+)", r"sqrt(\1)"),

    # Integrals
    (r"∫\s*(\w+)\s*d\s*(\w+)", r"integral(\1 d\2)"),

    # Equals
    (r"= =", r"="),

    # Minus spacing
    (r"(\d)\s*-\s*(\d)", r"\1-\2"),
]


# -------------------------------
# Core Functions
# -------------------------------

def apply_token_replacements(text: str) -> str:
    """
    Apply simple token-based replacements.
    """
    tokens = text.split()
    corrected_tokens = [
        TOKEN_REPLACEMENTS.get(token, token)
        for token in tokens
    ]
    return " ".join(corrected_tokens)


def apply_regex_rules(text: str) -> str:
    """
    Apply ordered regex correction rules.
    """
    corrected = text
    for pattern, replacement in REGEX_RULES:
        corrected = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)
    return corrected


def apply_ocr_corrections(
    text: str,
    confidence: float,
    confidence_threshold: float
) -> str:
    """
    Apply OCR correction rules conditionally.

    Rules are applied ONLY if OCR confidence is below threshold.
    """

    if confidence >= confidence_threshold:
        # High confidence → do nothing
        return text

    corrected = text
    corrected = apply_token_replacements(corrected)
    corrected = apply_regex_rules(corrected)

    return corrected


# -------------------------------
# Explainability Helper
# -------------------------------

def list_available_ocr_rules() -> Dict[str, int]:
    """
    Returns a summary of available OCR correction rules.
    Useful for debugging and audits.
    """
    return {
        "token_replacements": len(TOKEN_REPLACEMENTS),
        "regex_rules": len(REGEX_RULES)
    }
