from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from bson import ObjectId

class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return str(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class MemoryEntryBase(BaseModel):
    """Base model for memory entries."""
    content: str
    embedding: Optional[list[float]] = None
    metadata: Dict[str, Any] = {}
    confidence: float = 1.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class MemoryEntryCreate(MemoryEntryBase):
    """Model for creating new memory entries."""
    pass

class MemoryEntryUpdate(BaseModel):
    """Model for updating existing memory entries."""
    content: Optional[str] = None
    embedding: Optional[list[float]] = None
    metadata: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class MemoryEntryInDB(MemoryEntryBase):
    """Model for memory entries stored in the database."""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    class Config:
        json_encoders = {ObjectId: str}
        allow_population_by_field_name = True
        from_attributes = True  # Updated from orm_mode to from_attributes for Pydantic v2

# Helper function to convert MongoDB document to Pydantic model
def memory_entry_helper(entry) -> dict:
    """Helper function to convert MongoDB document to a dictionary."""
    if isinstance(entry.get('_id'), ObjectId):
        entry['_id'] = str(entry['_id'])
    return entry
