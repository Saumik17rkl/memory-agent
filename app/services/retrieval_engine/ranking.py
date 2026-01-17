"""
Memory Ranking Engine

Purpose:
- Combine semantic similarity, structural similarity, and topic match
- Produce a final ranked list of reusable memory candidates
- Enforce confidence and similarity thresholds

This module NEVER returns answers.
It only ranks memory relevance.
"""

from typing import List, Dict, Any
from app.services.confidence.thresholds import get_thresholds
from app.utils.logging import get_logger

logger = get_logger(__name__)


def rank_memories(
    semantic_matches: List[Dict[str, Any]],
    query: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Rank memory candidates using weighted scoring.

    Inputs:
    - semantic_matches: output from vector search
    - query: parsed problem (topic, variables, constraints)

    Output:
    - ranked list of memory references with final scores
    """

    thresholds = get_thresholds()
    weights = thresholds._raw["similarity"]["weights"]

    ranked = []

    for match in semantic_matches:
        base_similarity = match["similarity"]
        metadata = match.get("metadata", {})

        topic_score = _topic_score(
            query.get("topic"),
            metadata.get("topic")
        )

        structure_score = _structure_score(
            query.get("variables", []),
            query.get("constraints", []),
            metadata
        )

        final_score = (
            weights["semantic"] * base_similarity +
            weights["structure"] * structure_score +
            weights["topic"] * topic_score
        )

        if final_score < thresholds.similarity.hard_cutoff:
            continue

        ranked.append({
            "memory_id": match["memory_id"],
            "final_score": round(final_score, 3),
            "semantic_score": round(base_similarity, 3),
            "structure_score": round(structure_score, 3),
            "topic_score": topic_score,
        })

    ranked.sort(key=lambda x: x["final_score"], reverse=True)

    # Enforce max memory reuse limit
    ranked = ranked[: thresholds.memory.max_similar_cases]

    logger.info(
        "Memory ranking completed",
        extra={
            "candidates": len(ranked)
        }
    )

    return ranked


# -------------------------------
# Scoring helpers
# -------------------------------

def _topic_score(query_topic: str, memory_topic: str) -> float:
    """
    Topic match is binary by design.
    """
    return 1.0 if query_topic == memory_topic else 0.0


def _structure_score(
    query_vars: List[str],
    query_constraints: List[str],
    metadata: Dict[str, Any]
) -> float:
    """
    Structural similarity based on variable and constraint overlap.
    """

    mem_vars = metadata.get("variables", [])
    mem_constraints = metadata.get("constraints", [])

    var_overlap = _overlap_ratio(query_vars, mem_vars)
    constraint_overlap = _overlap_ratio(query_constraints, mem_constraints)

    return round((var_overlap + constraint_overlap) / 2, 3)


def _overlap_ratio(a: List[str], b: List[str]) -> float:
    """
    Computes Jaccard-like overlap ratio.
    """
    if not a or not b:
        return 0.0

    a_set, b_set = set(a), set(b)
    return len(a_set & b_set) / len(a_set | b_set)
