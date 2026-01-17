"""
Memory Entry Schema and Validation

Defines the structure and validation rules for memory entries.
"""

from typing import Dict, Any, Optional
from pydantic import BaseModel, validator, Field
from datetime import datetime

class MemoryEntryBase(BaseModel):
    """Base memory entry model with common fields."""
    input_text: str
    input_type: str
    problem_statement: str
    solution: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    metadata: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class MemoryEntryCreate(MemoryEntryBase):
    """Schema for creating a new memory entry."""
    pass

class MemoryEntryUpdate(BaseModel):
    """Schema for updating an existing memory entry."""
    solution: Optional[str] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    metadata: Optional[Dict[str, Any]] = None

class MemoryEntryInDB(MemoryEntryBase):
    """Memory entry as stored in the database."""
    id: str

    class Config:
        orm_mode = True

def validate_memory_entry(entry: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate a memory entry against the schema.
    
    Args:
        entry: The memory entry to validate
        
    Returns:
        The validated memory entry as a dictionary
        
    Raises:
        ValueError: If validation fails
    """
    try:
        # Try to create a MemoryEntryCreate instance which will validate the data
        validated = MemoryEntryCreate(**entry)
        return validated.dict()
    except Exception as e:
        raise ValueError(f"Invalid memory entry: {str(e)}")
