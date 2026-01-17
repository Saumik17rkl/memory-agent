"""
Memory Confidence Scoring

Determines whether a solved case is:
- worth storing
- safe to reuse later

This score directly controls:
- memory write (store vs skip)
- memory reuse (trust vs ignore)
"""

from typing import Dict, Any

from app.config.thresholds import (
    MIN_VERIFIER_CONFIDENCE,
    HARD_FAIL_CONFIDENCE
)


def compute_memory_confidence(memory_entry: Dict[str, Any]) -> float:
    """
    Compute confidence score for a memory entry.

    Score is based on:
    - verifier confidence (dominant factor)
    - HITL approval / correction
    - retrieval grounding
    - user feedback (weak signal)
    """

    score = 0.0

    # -------------------------
    # 1. Verifier confidence (primary signal)
    # -------------------------
    verifier_conf = memory_entry["verification"]["verifier_confidence"]

    if verifier_conf < HARD_FAIL_CONFIDENCE:
        return 0.0

    score += 0.6 * verifier_conf

    # -------------------------
    # 2. HITL contribution
    # -------------------------
    hitl = memory_entry.get("hitl")

    if hitl:
        if hitl.get("approval_status") == "approved":
            score += 0.2
        elif hitl.get("approval_status") == "corrected":
            score += 0.15
        elif hitl.get("approval_status") == "rejected":
            return 0.0

    # -------------------------
    # 3. Retrieval grounding
    # -------------------------
    retrieval = memory_entry.get("retrieval", {})

    if retrieval.get("retrieval_success"):
        score += 0.1

    # -------------------------
    # 4. User feedback (weak signal)
    # -------------------------
    feedback = memory_entry.get("feedback")

    if feedback:
        if feedback.get("user_rating") == "correct":
            score += 0.05
        elif feedback.get("user_rating") == "incorrect":
            score -= 0.1

    # -------------------------
    # 5. Clamp score
    # -------------------------
    score = max(0.0, min(score, 1.0))

    return round(score, 3)
