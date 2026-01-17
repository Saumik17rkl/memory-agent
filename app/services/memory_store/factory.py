# app/services/memory_store/factory.py
from typing import Optional
from app.services.memory_store.structured_store import StructuredMemoryStore
from app.services.memory_store.vector_store import VectorMemoryStore

def get_memory_store(store_type: str = None):
    """
    Factory function to get the appropriate memory store.
    
    Args:
        store_type: Type of store to return ('structured', 'vector', or None for default)
        
    Returns:
        An instance of the requested memory store
    """
    if store_type == 'structured':
        return StructuredMemoryStore()
    elif store_type == 'vector':
        return VectorMemoryStore()
    else:
        # Default to structured store
        return StructuredMemoryStore()