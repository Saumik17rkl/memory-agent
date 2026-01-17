"""
Write Memory API

Responsible for persisting verified or HITL-approved problem-solving traces
into the Memory & Self-Learning Agent.

This endpoint is ONLY called when:
- Verifier confidence >= threshold, OR
- HITL explicitly approves or corrects a solution
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime
import uuid
from app.config.database import get_database
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="", tags=["memory"])

class MemoryPayload(BaseModel):
    parsed_problem: Dict[str, Any]
    solution: Dict[str, Any]
    verification: Dict[str, Any]
    input: Dict[str, Any] = {}  # Made optional with default empty dict
    metadata: Dict[str, Any] = {}
    hitl: Optional[Dict[str, Any]] = None
    feedback: Optional[Dict[str, Any]] = None
    
@router.post("/memory/write")
async def write_memory(payload: MemoryPayload) -> Dict[str, Any]:
    try:
        db = get_database()
        memory_id = str(uuid.uuid4())
        current_time = datetime.utcnow()
        
        # Extract confidence from verification or default to 0.0
        confidence = payload.verification.get('confidence', 0.0)
        
        # Prepare the memory document
        memory_doc = {
            "memory_id": memory_id,
            "created_at": current_time,
            "updated_at": current_time,
            "confidence": confidence,  # Add confidence at root level
            "status": "active",
            **payload.dict()
        }

        # Insert into MongoDB
        result = db.memories.insert_one(memory_doc)
        
        logger.info(
            "Memory persisted successfully",
            extra={
                "memory_id": memory_id,
                "inserted_id": str(result.inserted_id)
            }
        )

        return {
            "status": "success",
            "memory_id": memory_id,
            "inserted_id": str(result.inserted_id)
        }
    except Exception as e:
        logger.error(f"Failed to write memory: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to write memory: {str(e)}"
        )