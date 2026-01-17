# app/api/similarity_search.py
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from app.services.memory_store import get_memory_store
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/search", tags=["search"])

@router.post("")
async def similarity_search(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Perform similarity search on stored vectors.
    
    Expected payload:
    - query_embedding: List[float] - The embedding vector to search with
    - top_k: int - Number of results to return (default: 5)
    """
    try:
        memory_store = get_memory_store('vector')
        
        # Get parameters with defaults
        query_embedding = payload.get("query_embedding")
        top_k = payload.get("top_k", 5)
        
        if not query_embedding:
            raise ValueError("query_embedding is required")
            
        results = memory_store.get_similar_vectors(
            query_vector=query_embedding,
            top_k=top_k
        )
        
        return {
            "status": "success",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Similarity search failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Similarity search failed: {str(e)}")