"""
Retrieval Engine

Responsible for:
- Computing similarity between current problem and past memories
- Ranking candidate memories using semantic + structural signals
- Filtering unsafe or low-confidence matches

This module MUST NOT:
- Return answers
- Modify memory
- Make solver decisions
"""

from app.services.retrieval_engine.similarity_logic import compute_similarity
from app.services.retrieval_engine.ranking import rank_candidates
from app.services.retrieval_engine.filters import apply_filters

__all__ = [
    "compute_similarity",
    "rank_candidates",
    "apply_filters",
]
