"""
API layer for the Memory & Self-Learning Agent.

This package exposes:
- read_memory: runtime memory retrieval
- write_memory: persistence after verification / HITL
- similarity_search: semantic + structural lookup
- health_check: deployment sanity endpoint
"""

from .health_check import router as health_router
from .read_memory import router as read_memory_router
from .write_memory import router as write_memory_router
from .similarity_search import router as similarity_search_router

__all__ = [
    "health_router",
    "read_memory_router",
    "write_memory_router",
    "similarity_search_router",
]