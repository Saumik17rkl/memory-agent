"""
Schema Validators

Purpose:
- Enforce strict schema validation for all inbound/outbound payloads
- Fail fast on malformed data
- Prevent memory poisoning and silent corruption

All validation errors MUST be explicit and blocking.
"""

from typing import Dict, Any, TypeVar, Type
from jsonschema import validate, ValidationError, Draft7Validator
from pathlib import Path
import json

from app.utils.logging import get_logger

T = TypeVar('T', dict, list)

logger = get_logger(__name__)


# -------------------------------
# Schema Loader
# -------------------------------

SCHEMA_DIR = Path("app/schemas")


def _load_schema(schema_file: str) -> Dict:
    schema_path = SCHEMA_DIR / schema_file
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema not found: {schema_path}")

    with open(schema_path, "r", encoding="utf-8") as f:
        return json.load(f)


# -------------------------------
# Validators
# -------------------------------

def validate_memory_entry(payload: Dict) -> None:
    """
    Validate full memory entry before persistence.
    """
    schema = _load_schema("memory_entry.schema.json")
    _validate(payload, schema, "MemoryEntry")


def validate_retrieval_request(payload: Dict) -> None:
    """
    Validate memory retrieval request from Solver Agent.
    """
    schema = _load_schema("retrieval_request.schema.json")
    _validate(payload, schema, "RetrievalRequest")


def validate_retrieval_response(payload: Dict) -> None:
    """
    Validate memory retrieval response before sending to Solver.
    """
    schema = _load_schema("retrieval_response.schema.json")
    _validate(payload, schema, "RetrievalResponse")


def validate_hitl_update(payload: Dict) -> None:
    """
    Validate HITL correction payload.
    """
    schema = _load_schema("hitl_update.schema.json")
    _validate(payload, schema, "HITLUpdate")


def validate_feedback(payload: Dict) -> None:
    """
    Validate user feedback payload.
    """
    schema = _load_schema("feedback.schema.json")
    _validate(payload, schema, "UserFeedback")


# -------------------------------
# Generic Schema Validation
# -------------------------------

def validate_schema(data: Any, schema: dict) -> None:
    """
    Generic schema validator that can be used throughout the application.
    
    Args:
        data: The data to validate (dict or list)
        schema: The JSON Schema to validate against
        
    Raises:
        ValidationError: If the data doesn't match the schema
    """
    try:
        Draft7Validator(schema).validate(data)
    except ValidationError as e:
        logger.error(f"Schema validation failed: {e.message}")
        raise

# -------------------------------
# Core Validation Logic
# -------------------------------

def _validate(payload: Dict, schema: Dict, schema_name: str) -> None:
    """
    Shared validation logic with hard failure.
    """
    try:
        validate(instance=payload, schema=schema)
    except ValidationError as e:
        logger.error(
            "Schema validation failed",
            extra={
                "schema": schema_name,
                "error": e.message,
                "path": list(e.path),
            }
        )
        raise ValueError(
            f"{schema_name} validation error: {e.message}"
        ) from e

    logger.debug(
        "Schema validation passed",
        extra={"schema": schema_name}
    )
