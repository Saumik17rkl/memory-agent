"""
Hashing Utilities

Purpose:
- Generate stable fingerprints for inputs and parsed problems
- Enable deduplication in memory
- Support traceability across agents and sessions

IMPORTANT:
- These hashes are NOT for security
- They are for identity and consistency
"""

import hashlib
import json
from typing import Any, Dict


# -------------------------------
# Core Hashing

def generate_fingerprint(data: Any) -> str:
    """
    Generate a fingerprint for any JSON-serializable data.
    
    Args:
        data: Any JSON-serializable data
        
    Returns:
        str: A stable SHA-256 hash string
    """
    if isinstance(data, dict):
        return hash_dict(data)
    elif isinstance(data, str):
        return stable_hash(data)
    else:
        # Convert to string and hash for other types
        return stable_hash(json.dumps(data, sort_keys=True))
# -------------------------------

def stable_hash(value: str) -> str:
    """
    Generate a stable SHA-256 hash for a string.
    """
    if not isinstance(value, str):
        raise TypeError("stable_hash expects a string")

    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def hash_dict(data: Dict[str, Any]) -> str:
    """
    Generate a stable hash for a dictionary by:
    - Sorting keys
    - Serializing deterministically
    """

    if not isinstance(data, dict):
        raise TypeError("hash_dict expects a dictionary")

    normalized = json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )

    return stable_hash(normalized)


# -------------------------------
# Domain-Specific Fingerprints
# -------------------------------

def input_fingerprint(
    input_type: str,
    normalized_text: str
) -> str:
    """
    Fingerprint for raw user input (after OCR / ASR normalization).
    """

    payload = {
        "input_type": input_type,
        "normalized_text": normalized_text.strip()
    }
    return hash_dict(payload)


def problem_fingerprint(
    problem_text: str,
    topic: str,
    variables: list | None = None,
    constraints: list | None = None
) -> str:
    """
    Fingerprint for parsed math problems.
    Used to detect near-duplicate problems.
    """

    payload = {
        "problem_text": problem_text.strip(),
        "topic": topic,
        "variables": sorted(variables or []),
        "constraints": sorted(constraints or [])
    }

    return hash_dict(payload)


# -------------------------------
# Session-Level Utilities
# -------------------------------

def combine_hashes(*hashes: str) -> str:
    """
    Combine multiple hashes into a single fingerprint.
    Useful for session-level or multi-stage tracing.
    """

    combined = "|".join(hashes)
    return stable_hash(combined)
