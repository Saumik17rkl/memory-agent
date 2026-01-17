"""
Correction Rules Package

Handles normalization and correction of noisy OCR / ASR outputs
using learned patterns from Memory.

Includes:
- OCR correction rules
- ASR (speech-to-text) correction rules
- General math text normalization
"""

from app.services.correction_rules.ocr_rules import apply_ocr_corrections
from app.services.correction_rules.asr_rules import apply_asr_corrections
from app.services.correction_rules.normalization import normalize_math_text

__all__ = [
    "apply_ocr_corrections",
    "apply_asr_corrections",
    "normalize_math_text",
]
