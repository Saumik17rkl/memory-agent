"""
Solution Pattern Extractor

Purpose:
- Extract reusable solution strategies from verified problems
- Provide hints to Solver Agent without leaking final answers
- Enable memory reuse WITHOUT hallucination

Key principle:
Patterns describe APPROACH, not RESULTS.
"""

from typing import Dict, List
from app.utils.logging import get_logger

logger = get_logger(__name__)


# -------------------------------
# Canonical Solution Patterns
# -------------------------------

KNOWN_PATTERNS = {
    "algebra": [
        "rearrange_equation",
        "substitute_variable",
        "factorize_expression",
        "apply_identity",
        "check_domain_constraints"
    ],
    "probability": [
        "define_sample_space",
        "count_favorable_outcomes",
        "use_complement_rule",
        "apply_conditional_probability",
        "check_independence"
    ],
    "calculus": [
        "simplify_expression",
        "apply_limit_laws",
        "differentiate_function",
        "set_derivative_zero",
        "verify_extrema"
    ],
    "linear_algebra": [
        "represent_as_matrix",
        "apply_row_operations",
        "compute_determinant",
        "check_linear_dependence",
        "verify_solution"
    ]
}


# -------------------------------
# Pattern Extraction Logic
# -------------------------------

def extract_solution_patterns(
    memory_entry: Dict
) -> List[str]:
    """
    Extract reusable solution patterns from a memory entry.

    Input:
    - Full memory entry (already verified / HITL-approved)

    Output:
    - List of abstract solution strategies
    """

    topic = memory_entry["parsed_problem"]["topic"]
    strategy = memory_entry["solution"]["solver_strategy"].lower()

    patterns = []

    # 1. Topic-based baseline patterns
    patterns.extend(KNOWN_PATTERNS.get(topic, []))

    # 2. Strategy keyword-based extraction
    if "substitute" in strategy:
        patterns.append("substitute_variable")

    if "factor" in strategy:
        patterns.append("factorize_expression")

    if "derivative" in strategy:
        patterns.append("differentiate_function")

    if "limit" in strategy:
        patterns.append("apply_limit_laws")

    if "probability" in strategy or "sample space" in strategy:
        patterns.append("define_sample_space")

    # 3. De-duplicate while preserving order
    seen = set()
    unique_patterns = []
    for p in patterns:
        if p not in seen:
            seen.add(p)
            unique_patterns.append(p)

    logger.info(
        "Solution patterns extracted",
        extra={
            "topic": topic,
            "patterns": unique_patterns
        }
    )

    return unique_patterns


# -------------------------------
# Explainability Helper
# -------------------------------

def list_known_patterns() -> Dict[str, List[str]]:
    """
    Returns all known solution patterns by topic.
    Useful for audits and debugging.
    """
    return KNOWN_PATTERNS
