"""
Read Memory API

Responsible for retrieving memory entries from the Memory & Self-Learning Agent.
Supports both direct lookup by ID and search by content/metadata.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from app.config.database import get_database
from app.utils.logging import get_logger
from datetime import datetime

logger = get_logger(__name__)
router = APIRouter(prefix="/memory", tags=["memory"])

class MemoryResponse(BaseModel):
    memory_id: str
    input: Dict[str, Any]
    parsed_problem: Dict[str, Any]
    solution: Dict[str, Any]
    verification: Dict[str, Any]
    confidence: float
    created_at: datetime
    updated_at: datetime
    status: str
    metadata: Dict[str, Any] = {}
    hitl: Optional[Dict[str, Any]] = None
    feedback: Optional[Dict[str, Any]] = None

@router.get("/read/{memory_id}", response_model=MemoryResponse)
async def read_memory(memory_id: str):
    """Retrieve a specific memory by its ID."""
    try:
        db = get_database()
        memory = db.memories.find_one(
            {"memory_id": memory_id}, 
            {"_id": 0}  # Exclude MongoDB's _id field
        )
        
        if not memory:
            raise HTTPException(
                status_code=404,
                detail=f"Memory with ID {memory_id} not found"
            )
            
        return memory
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reading memory {memory_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve memory: {str(e)}"
        )

@router.get("/search", response_model=List[MemoryResponse])
async def search_memories(
    query: str = Query("", description="Search query string"),
    topic: Optional[str] = Query(None, description="Filter by topic"),
    min_confidence: float = Query(0.0, description="Minimum confidence score"),
    limit: int = Query(10, le=100, description="Maximum number of results (max 100)"),
    skip: int = Query(0, ge=0, description="Number of results to skip")
):
    """Search memories by content, topic, or other criteria."""
    try:
        db = get_database()
        search_filter = {"confidence": {"$gte": min_confidence}}
        
        # Add topic filter if provided
        if topic:
            search_filter["parsed_problem.topic"] = topic

        # Text search
        if query:
            # Text search pipeline
            pipeline = [
                {"$match": {
                    **search_filter,
                    "$text": {"$search": query}
                }},
                {"$addFields": {
                    "score": {"$meta": "textScore"}
                }},
                {"$sort": {"score": -1}},
                {"$skip": skip},
                {"$limit": limit},
                {"$project": {"_id": 0, "score": 0}}
            ]
            return list(db.memories.aggregate(pipeline))
        else:
            # Regular query without text search
            cursor = db.memories.find(
                search_filter,
                {"_id": 0}
            ).sort("created_at", -1).skip(skip).limit(limit)
            return list(cursor)

    except Exception as e:
        logger.error(f"Search failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )