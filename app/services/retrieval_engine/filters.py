"""
Retrieval Filters

Purpose:
- Apply hard constraints before similarity ranking
- Prevent cross-topic, low-confidence, or unsafe memory reuse
- Keep memory influence conservative and auditable

IMPORTANT:
Filtering happens BEFORE ranking.
If a memory fails here, it never reaches the solver.
"""

from typing import List, Dict, Any
from app.services.confidence.thresholds import get_thresholds
from app.utils.logging import get_logger

logger = get_logger(__name__)


# -------------------------------
# Core Filters
# -------------------------------

def filter_by_topic(
    candidates: List[Dict[str, Any]],
    topic: str
) -> List[Dict[str, Any]]:
    """
    Allow only memories from the same math topic.
    """
    filtered = [
        c for c in candidates
        if c.get("metadata", {}).get("topic") == topic
    ]

    logger.debug(
        "Filter by topic applied",
        extra={
            "topic": topic,
            "before": len(candidates),
            "after": len(filtered)
        }
    )
    return filtered


def filter_by_confidence(
    candidates: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Remove memories below reuse confidence threshold.
    """
    thresholds = get_thresholds()
    min_conf = thresholds.memory.min_reuse_confidence

    filtered = [
        c for c in candidates
        if c.get("metadata", {}).get("confidence", 0) >= min_conf
    ]

    logger.debug(
        "Filter by confidence applied",
        extra={
            "min_confidence": min_conf,
            "before": len(candidates),
            "after": len(filtered)
        }
    )
    return filtered


def filter_by_constraints(
    candidates: List[Dict[str, Any]],
    constraints: List[str]
) -> List[Dict[str, Any]]:
    """
    Filter memories whose constraints conflict with current problem.

    Conservative rule:
    - If constraints exist and memory has incompatible constraints → drop it
    """
    if not constraints:
        return candidates

    filtered = []
    for c in candidates:
        mem_constraints = c.get("metadata", {}).get("constraints", [])
        if not mem_constraints:
            filtered.append(c)
            continue

        # simple string overlap check (intentionally conservative)
        if any(mc in constraints for mc in mem_constraints):
            filtered.append(c)

    logger.debug(
        "Filter by constraints applied",
        extra={
            "before": len(candidates),
            "after": len(filtered)
        }
    )
    return filtered


# -------------------------------
# Filter Pipeline
# -------------------------------

def apply_retrieval_filters(
    candidates: List[Dict[str, Any]],
    topic: str,
    constraints: List[str] | None = None
) -> List[Dict[str, Any]]:
    """
    Apply all hard filters in correct order.
    """

    constraints = constraints or []

    logger.info(
        "Applying retrieval filters",
        extra={"initial_candidates": len(candidates)}
    )

    filtered = filter_by_topic(candidates, topic)
    filtered = filter_by_confidence(filtered)
    filtered = filter_by_constraints(filtered, constraints)

    logger.info(
        "Retrieval filtering completed",
        extra={"final_candidates": len(filtered)}
    )

    return filtered
