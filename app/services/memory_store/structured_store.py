"""
Structured Memory Store

Purpose:
- Persist full, verified memory entries in MongoDB
- Act as the ground-truth log for all learning and reuse
- Enable debugging, replay, and evaluation

This store is NOT for similarity search.
That is handled separately by the vector store.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

from app.config.database import mongo_config
from app.utils.logging import get_logger

logger = get_logger(__name__)


class StructuredMemoryStore:
    """
    Stores memory entries in MongoDB with full audit capabilities.
    """

    def __init__(self):
        """Initialize MongoDB connection and collection."""
        self.db = mongo_config.get_database()
        self.collection = self.db.memories
        # Create indexes for common queries
        self.collection.create_index("memory_id", unique=True)
        self.collection.create_index("stored_at")
        logger.info("Initialized MongoDB structured memory store")

    # -------------------------------
    # Public API
    # -------------------------------

    def save(self, memory_entry: Dict[str, Any]) -> str:
        """
        Persist a validated memory entry to MongoDB.

        Args:
            memory_entry: The memory data to save
            
        Returns:
            str: Unique identifier for this memory entry
        """
        memory_id = self._generate_memory_id()
        stored_at = datetime.utcnow()

        record = {
            "memory_id": memory_id,
            "stored_at": stored_at,
            "updated_at": stored_at,
            "data": memory_entry,
        }

        try:
            result = self.collection.insert_one(record)
            logger.info(
                "Structured memory entry stored",
                extra={"memory_id": memory_id, "inserted_id": str(result.inserted_id)}
            )
            return memory_id
        except Exception as e:
            logger.error(
                "Failed to save memory entry",
                extra={"error": str(e), "memory_entry": memory_entry}
            )
            raise

    def load(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """
        Load a single memory entry by ID from MongoDB.

        Args:
            memory_id: The ID of the memory to retrieve
            
        Returns:
            Dict containing the memory data or None if not found
        """
        try:
            record = self.collection.find_one({"memory_id": memory_id}, {"_id": 0})
            if not record:
                logger.warning(
                    "Memory entry not found",
                    extra={"memory_id": memory_id}
                )
                return None
            return record
        except Exception as e:
            logger.error(
                "Failed to load memory entry",
                extra={"memory_id": memory_id, "error": str(e)}
            )
            raise

    def search(self, query: Dict[str, Any], limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for memories matching the query.
        
        Args:
            query: MongoDB query dictionary
            limit: Maximum number of results to return
            
        Returns:
            List of matching memory records
        """
        try:
            cursor = self.collection.find(
                query,
                {"_id": 0}
            ).sort("stored_at", -1).limit(limit)
            return list(cursor)
        except Exception as e:
            logger.error(
                "Failed to search memory entries",
                extra={"query": query, "error": str(e)}
            )
            raise

    def update(self, memory_id: str, update_data: Dict[str, Any]) -> bool:
        """
        Update an existing memory entry.
        
        Args:
            memory_id: The ID of the memory to update
            update_data: Dictionary of fields to update
            
        Returns:
            bool: True if update was successful, False otherwise
        """
        try:
            update_data["updated_at"] = datetime.utcnow()
            result = self.collection.update_one(
                {"memory_id": memory_id},
                {"$set": {"data": update_data, "updated_at": datetime.utcnow()}}
            )
            updated = result.modified_count > 0
            if updated:
                logger.info(
                    "Memory entry updated",
                    extra={"memory_id": memory_id}
                )
            return updated
        except Exception as e:
            logger.error(
                "Failed to update memory entry",
                extra={"memory_id": memory_id, "error": str(e)}
            )
            raise

    def delete(self, memory_id: str) -> bool:
        """
        Delete a memory entry by ID.
        
        Args:
            memory_id: The ID of the memory to delete
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        try:
            result = self.collection.delete_one({"memory_id": memory_id})
            deleted = result.deleted_count > 0
            if deleted:
                logger.info(
                    "Memory entry deleted",
                    extra={"memory_id": memory_id}
                )
            return deleted
        except Exception as e:
            logger.error(
                "Failed to delete memory entry",
                extra={"memory_id": memory_id, "error": str(e)}
            )
            raise

    # -------------------------------
    # Internal helpers
    # -------------------------------

    @staticmethod
    def _generate_memory_id() -> str:
        """
        Generate a globally unique memory identifier.
        """
        return str(uuid.uuid4())
