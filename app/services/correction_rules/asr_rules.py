"""
ASR Correction Rules

Applies memory-backed and rule-based corrections to
speech-to-text (ASR) output for math problems.

IMPORTANT:
- Corrections are applied ONLY when ASR confidence is low
- Corrections must be explainable and reversible
- No aggressive rewriting (math safety > prettiness)
"""

from typing import List, Tuple
import re

from app.services.confidence.thresholds import get_thresholds
from app.utils.logging import get_logger

logger = get_logger(__name__)

# -------------------------------------------------
# Static ASR → Math correction rules
# (Curated, not exhaustive)
# -------------------------------------------------

ASR_CORRECTION_RULES: List[Tuple[str, str]] = [
    # powers and roots
    (r"\b(square root of)\b", "sqrt"),
    (r"\b(cube root of)\b", "cbrt"),
    (r"\b(raised to the power of|power)\b", "^"),

    # operators
    (r"\b(plus)\b", "+"),
    (r"\b(minus)\b", "-"),
    (r"\b(times|multiplied by)\b", "*"),
    (r"\b(divided by|over)\b", "/"),

    # equality and relations
    (r"\b(equals|equal to|is equal to)\b", "="),
    (r"\b(greater than)\b", ">"),
    (r"\b(less than)\b", "<"),
    (r"\b(greater than or equal to)\b", ">="),
    (r"\b(less than or equal to)\b", "<="),

    # calculus
    (r"\b(derivative of)\b", "d/dx"),
    (r"\b(limit of)\b", "lim"),
    (r"\b(with respect to x)\b", "wrt x"),

    # common mis-hearings
    (r"\b(ex)\b", "x"),
    (r"\b(why)\b", "y"),
    (r"\b(modulas|modulus)\b", "mod"),
]

# -------------------------------------------------
# Core correction function
# -------------------------------------------------

def apply_asr_corrections(
    text: str,
    asr_confidence: float
) -> dict:
    """
    Apply ASR correction rules if confidence is below threshold.

    Returns:
    {
        "corrected_text": str,
        "rules_applied": List[str],
        "corrections_applied": bool
    }
    """

    thresholds = get_thresholds().corrections

    # High-confidence ASR → do nothing
    if asr_confidence >= thresholds.apply_below_confidence:
        logger.info("ASR confidence high, skipping corrections")
        return {
            "corrected_text": text,
            "rules_applied": [],
            "corrections_applied": False
        }

    corrected_text = text
    rules_applied = []

    logger.info(
        "Applying ASR correction rules",
        extra={"asr_confidence": asr_confidence}
    )

    for pattern, replacement in ASR_CORRECTION_RULES:
        if len(rules_applied) >= thresholds.max_rules_per_input:
            break

        if re.search(pattern, corrected_text, flags=re.IGNORECASE):
            corrected_text = re.sub(
                pattern,
                replacement,
                corrected_text,
                flags=re.IGNORECASE
            )
            rules_applied.append(f"{pattern} → {replacement}")

    return {
        "corrected_text": corrected_text,
        "rules_applied": rules_applied,
        "corrections_applied": len(rules_applied) > 0
    }
