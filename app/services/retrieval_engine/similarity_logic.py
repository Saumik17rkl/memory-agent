"""
Similarity Logic for Memory Retrieval

Purpose:
- Combine semantic similarity with structural and topic similarity
- Prevent unsafe memory reuse
- Produce an interpretable similarity score

This module DOES NOT:
- Perform vector search (handled by vector_store)
- Decide reuse (thresholds handle that)
"""

from typing import Dict, List
from app.services.confidence.thresholds import get_thresholds
from app.utils.logging import get_logger

logger = get_logger(__name__)


# -------------------------------
# Structural Similarity
# -------------------------------

def structural_similarity(
    query: Dict,
    candidate: Dict
) -> float:
    """
    Compare variables and constraints overlap.
    Returns value in [0, 1].
    """

    q_vars = set(query.get("variables", []))
    c_vars = set(candidate.get("variables", []))

    q_cons = set(query.get("constraints", []))
    c_cons = set(candidate.get("constraints", []))

    var_score = (
        len(q_vars & c_vars) / max(len(q_vars | c_vars), 1)
    )

    constraint_score = (
        len(q_cons & c_cons) / max(len(q_cons | c_cons), 1)
    )

    # Weighted average (variables matter more than constraints)
    return 0.6 * var_score + 0.4 * constraint_score


# -------------------------------
# Topic Similarity
# -------------------------------

def topic_similarity(
    query_topic: str,
    candidate_topic: str
) -> float:
    """
    Strict topic matching.
    """
    return 1.0 if query_topic == candidate_topic else 0.0


# -------------------------------
# Combined Similarity Score
# -------------------------------

def compute_combined_similarity(
    semantic_score: float,
    query: Dict,
    candidate: Dict
) -> float:
    """
    Compute final similarity score using weighted components.
    """

    thresholds = get_thresholds()
    weights = thresholds.similarity.weights

    struct_score = structural_similarity(query, candidate)
    topic_score = topic_similarity(
        query_topic=query.get("topic"),
        candidate_topic=candidate.get("topic"),
    )

    combined = (
        weights["semantic"] * semantic_score +
        weights["structure"] * struct_score +
        weights["topic"] * topic_score
    )

    logger.debug(
        "Similarity computed",
        extra={
            "semantic": semantic_score,
            "structural": struct_score,
            "topic": topic_score,
            "combined": combined,
        }
    )

    return combined


# -------------------------------
# Hard Filter
# -------------------------------

def passes_hard_filters(
    similarity_score: float
) -> bool:
    """
    Apply non-negotiable cutoff.
    """
    thresholds = get_thresholds()
    return similarity_score >= thresholds.similarity.hard_cutoff
