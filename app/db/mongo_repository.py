from typing import List, Dict, Any, Optional
from datetime import datetime
from bson import ObjectId
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config.database import get_database
from app.models.memory_entry import MemoryEntryCreate, MemoryEntryUpdate, MemoryEntryInDB, memory_entry_helper

class MongoDBRepository:
    """Repository for handling MongoDB operations for memory entries."""
    
    def __init__(self, collection_name: str = "memory_entries"):
        """Initialize the repository with a MongoDB collection name."""
        self.db: Database = get_database()
        self.collection: Collection = self.db[collection_name]
        self._create_indexes()
    
    def _create_indexes(self):
        """Create necessary indexes for the collection."""
        # Create a TTL index for auto-expiring documents
        self.collection.create_index("created_at", expireAfterSeconds=0)
        
        # Create a text index for full-text search
        self.collection.create_index([("content", "text")])
        
        # Create a 2dsphere index for geospatial queries
        if "metadata.location" in next(self.collection.list_indexes()):
            self.collection.create_index([("metadata.location", "2dsphere")])
    
    async def create(self, entry: MemoryEntryCreate) -> MemoryEntryInDB:
        """Create a new memory entry."""
        entry_dict = entry.dict(exclude_unset=True)
        entry_dict["created_at"] = datetime.utcnow()
        entry_dict["updated_at"] = datetime.utcnow()
        
        try:
            result = self.collection.insert_one(entry_dict)
            return self.get_by_id(result.inserted_id)
        except DuplicateKeyError as e:
            raise ValueError(f"Duplicate key error: {str(e)}")
    
    def get_by_id(self, entry_id: str) -> Optional[MemoryEntryInDB]:
        """Get a memory entry by its ID."""
        if not ObjectId.is_valid(entry_id):
            return None
            
        entry = self.collection.find_one({"_id": ObjectId(entry_id)})
        if entry:
            return MemoryEntryInDB(**memory_entry_helper(entry))
        return None
    
    def update(self, entry_id: str, entry: MemoryEntryUpdate) -> Optional[MemoryEntryInDB]:
        """Update an existing memory entry."""
        if not ObjectId.is_valid(entry_id):
            return None
            
        update_data = entry.dict(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()
        
        result = self.collection.update_one(
            {"_id": ObjectId(entry_id)},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            return None
            
        return self.get_by_id(entry_id)
    
    def delete(self, entry_id: str) -> bool:
        """Delete a memory entry by its ID."""
        if not ObjectId.is_valid(entry_id):
            return False
            
        result = self.collection.delete_one({"_id": ObjectId(entry_id)})
        return result.deleted_count > 0
    
    def list_entries(
        self,
        skip: int = 0,
        limit: int = 100,
        **filters
    ) -> List[MemoryEntryInDB]:
        """List memory entries with optional filtering and pagination."""
        cursor = self.collection.find(filters).skip(skip).limit(limit)
        return [MemoryEntryInDB(**memory_entry_helper(entry)) for entry in cursor]
    
    def search_by_embedding(
        self,
        embedding: List[float],
        limit: int = 10,
        min_score: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search for similar memory entries using vector similarity."""
        pipeline = [
            {
                "$vectorSearch": {
                    "index": "vector_index",
                    "path": "embedding",
                    "queryVector": embedding,
                    "numCandidates": 100,
                    "limit": limit,
                }
            },
            {
                "$addFields": {
                    "score": {"$meta": "vectorSearchScore"}
                }
            },
            {
                "$match": {
                    "score": {"$gte": min_score}
                }
            },
            {"$sort": {"score": -1}}
        ]
        
        results = list(self.collection.aggregate(pipeline))
        return [memory_entry_helper(result) for result in results]
    
    def create_indexes(self):
        """Create necessary indexes for the collection."""
        # Create a vector search index if it doesn't exist
        index_name = "vector_index"
        existing_indexes = self.collection.list_indexes()
        
        if not any(index.get("name") == index_name for index in existing_indexes):
            self.collection.create_index(
                [("embedding", "vector")],
                name=index_name,
                vectorOptions={
                    "type": "vector",
                    "dimensions": len(next(self.collection.find({"embedding": {"$exists": True}}, {"embedding": 1, "_id": 0}).limit(1), {}).get("embedding", [])),
                    "similarity": "cosine"
                }
            )

# Create a singleton instance
memory_repository = MongoDBRepository()
