"""
Math Text Normalization Module

Purpose:
- Normalize OCR / ASR outputs into parser-friendly math text
- Apply ONLY safe, deterministic transformations
- Never guess missing math
- Never change mathematical meaning

This module runs BEFORE the Parser Agent.
"""

import re
from typing import Dict


# -----------------------------
# BASIC NORMALIZATION RULES
# -----------------------------

COMMON_REPLACEMENTS: Dict[str, str] = {
    "×": "*",
    "÷": "/",
    "−": "-",
    "–": "-",
    "—": "-",
    "π": "pi",
    "√": "sqrt",
    "∫": "integral",
    "∞": "infinity",
    "∑": "sum",
    "∂": "partial",
}


# -----------------------------
# NORMALIZATION FUNCTIONS
# -----------------------------

def normalize_symbols(text: str) -> str:
    """
    Replace common math symbols with ASCII equivalents.
    """
    for symbol, replacement in COMMON_REPLACEMENTS.items():
        text = text.replace(symbol, replacement)
    return text


def normalize_whitespace(text: str) -> str:
    """
    Collapse excessive whitespace.
    """
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_exponents(text: str) -> str:
    """
    Normalize exponent expressions:
    - x squared → x^2
    - x cube → x^3
    - x power 4 → x^4
    """
    text = re.sub(r"\b(\w+)\s+squared\b", r"\1^2", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(\w+)\s+cube(d)?\b", r"\1^3", text, flags=re.IGNORECASE)
    text = re.sub(
        r"\b(\w+)\s+(to the power of|power)\s+(\d+)\b",
        r"\1^\3",
        text,
        flags=re.IGNORECASE,
    )
    return text


def normalize_functions(text: str) -> str:
    """
    Normalize common spoken math functions.
    """
    replacements = {
        "square root of": "sqrt",
        "logarithm of": "log",
        "natural log of": "ln",
        "modulus of": "mod",
        "absolute value of": "abs",
    }

    for phrase, replacement in replacements.items():
        text = re.sub(
            phrase,
            replacement,
            text,
            flags=re.IGNORECASE,
        )
    return text


def normalize_equals(text: str) -> str:
    """
    Normalize equality expressions.
    """
    text = re.sub(r"\bis equal to\b", "=", text, flags=re.IGNORECASE)
    text = re.sub(r"\bequals\b", "=", text, flags=re.IGNORECASE)
    return text


# -----------------------------
# PIPELINE ENTRYPOINT
# -----------------------------

def normalize_math_text(text: str) -> str:
    """
    Full normalization pipeline.

    Order MATTERS.
    """
    text = normalize_symbols(text)
    text = normalize_exponents(text)
    text = normalize_functions(text)
    text = normalize_equals(text)
    text = normalize_whitespace(text)
    return text
