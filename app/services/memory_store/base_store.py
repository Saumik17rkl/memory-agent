"""
Base Memory Store Interface.

Defines the required contract for all memory storage backends
(structured store, vector store, feedback store).

RULES:
- No implementation logic here
- No storage assumptions
- No side effects
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List


class BaseMemoryStore(ABC):
    """
    Abstract base class for memory storage.

    Every concrete memory store MUST implement these methods.
    """

    @abstractmethod
    def save(self, data: Dict[str, Any]) -> str:
        """
        Persist a memory record.

        Args:
            data: Validated memory payload

        Returns:
            memory_id: Unique identifier for the stored memory
        """
        raise NotImplementedError

    @abstractmethod
    def get(self, memory_id: str) -> Dict[str, Any]:
        """
        Retrieve a memory record by ID.

        Args:
            memory_id: Unique memory identifier

        Returns:
            Stored memory entry
        """
        raise NotImplementedError

    @abstractmethod
    def list(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        List recent memory records.

        Args:
            limit: Max number of records to return

        Returns:
            List of memory entries
        """
        raise NotImplementedError

    @abstractmethod
    def delete(self, memory_id: str) -> None:
        """
        Delete a memory record.

        Used for:
        - Hard failures
        - GDPR / cleanup
        - Low-confidence purge

        Args:
            memory_id: Unique memory identifier
        """
        raise NotImplementedError
