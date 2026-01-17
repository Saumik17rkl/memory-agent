"""
Centralized Logging Utility

Purpose:
- Provide consistent, structured logging across the Memory Agent
- Make logs machine-parsable (for debugging, audits, monitoring)
- Avoid ad-hoc print statements and logger misconfiguration

Design rules:
- One logger per module (__name__)
- No logging configuration scattered elsewhere
"""

import logging
import sys
from typing import Optional


# -------------------------------
# Log Formatter
# -------------------------------

class StructuredFormatter(logging.Formatter):
    """
    Structured log formatter for consistent logs.
    """

    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Attach structured extras if present
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            log_record.update(record.extra)

        return str(log_record)


# -------------------------------
# Logger Factory
# -------------------------------

def get_logger(
    name: str,
    level: Optional[int] = logging.INFO
) -> logging.Logger:
    """
    Create or retrieve a configured logger.

    Usage:
        logger = get_logger(__name__)
    """

    logger = logging.getLogger(name)

    # Prevent duplicate handlers
    if logger.handlers:
        return logger

    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredFormatter())

    logger.addHandler(handler)
    logger.propagate = False

    return logger
