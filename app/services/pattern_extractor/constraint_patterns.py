"""
Constraint Pattern Extractor

Purpose:
- Identify reusable constraint patterns from solved problems
- Help verifier & solver avoid domain violations
- Enable safe memory reuse (WITHOUT copying answers)

Examples:
- x > 0 for ln(x)
- denominator ≠ 0
- probability values ∈ [0, 1]
"""

from typing import List, Dict
import re


# -------------------------------
# Canonical Constraint Patterns
# -------------------------------

CANONICAL_CONSTRAINTS = {
    "log_domain": {
        "pattern": r"log\s*\(?\s*([a-zA-Z0-9_]+)\s*\)?",
        "constraint": r"\1 > 0",
        "description": "Logarithm argument must be positive"
    },
    "ln_domain": {
        "pattern": r"ln\s*\(?\s*([a-zA-Z0-9_]+)\s*\)?",
        "constraint": r"\1 > 0",
        "description": "Natural log argument must be positive"
    },
    "sqrt_domain": {
        "pattern": r"sqrt\s*\(?\s*([a-zA-Z0-9_]+)\s*\)?",
        "constraint": r"\1 ≥ 0",
        "description": "Square root argument must be non-negative"
    },
    "division_domain": {
        "pattern": r"/\s*([a-zA-Z0-9_]+)",
        "constraint": r"\1 ≠ 0",
        "description": "Denominator cannot be zero"
    },
    "probability_range": {
        "pattern": r"probability|P\s*\(",
        "constraint": "0 ≤ P ≤ 1",
        "description": "Probability values must be between 0 and 1"
    }
}


# -------------------------------
# Core Functions
# -------------------------------

def extract_constraints(problem_text: str) -> List[str]:
    """
    Extract implicit domain constraints from problem text.
    """
    constraints = []

    for rule in CANONICAL_CONSTRAINTS.values():
        match = re.search(rule["pattern"], problem_text, flags=re.IGNORECASE)
        if match:
            constraint = rule["constraint"]
            if "\\" in constraint:
                constraint = re.sub(rule["pattern"], constraint, problem_text)
            constraints.append(constraint)

    return list(set(constraints))


def validate_constraints(
    constraints: List[str],
    known_constraints: List[str] | None = None
) -> Dict[str, List[str]]:
    """
    Compare extracted constraints with known constraints.

    Returns:
    - missing_constraints
    - redundant_constraints
    """

    known_constraints = known_constraints or []

    missing = [
        c for c in constraints
        if c not in known_constraints
    ]

    redundant = [
        c for c in known_constraints
        if c not in constraints
    ]

    return {
        "missing_constraints": missing,
        "redundant_constraints": redundant
    }


def list_supported_constraint_patterns() -> List[Dict[str, str]]:
    """
    Returns supported constraint patterns for audits & explainability.
    """
    return [
        {
            "description": rule["description"],
            "constraint": rule["constraint"]
        }
        for rule in CANONICAL_CONSTRAINTS.values()
    ]
