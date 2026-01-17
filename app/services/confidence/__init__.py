"""
Confidence module for the Memory & Self-Learning Agent.

This package is responsible for:
- Computing confidence scores for memory entries
- Defining thresholds that control memory storage and reuse
- Preventing low-quality or unverified information from polluting memory

NO business logic should live outside this package.
"""

from app.services.confidence.memory_confidence import compute_memory_confidence
from app.services.confidence.thresholds import (
    MEMORY_STORE_THRESHOLD,
    MEMORY_REUSE_THRESHOLD,
)

__all__ = [
    "compute_memory_confidence",
    "MEMORY_STORE_THRESHOLD",
    "MEMORY_REUSE_THRESHOLD",
]
