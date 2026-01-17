"""
Stale Memory Check

Purpose:
- Identify memory entries that are no longer reliable
- Prevent outdated or low-quality memories from influencing runtime decisions
- Support safe pruning and retraining-free self-maintenance

This script DOES NOT delete memory automatically.
It only FLAGS candidates for review or pruning.
"""

from datetime import datetime, timedelta
from typing import Dict, List
import json
from pathlib import Path

from app.services.confidence.thresholds import get_thresholds
from app.utils.logging import get_logger

logger = get_logger(__name__)


# -------------------------------
# Configuration
# -------------------------------

MEMORY_LOG_PATH = Path("storage/structured_logs/memory_entries.jsonl")

# How old a memory must be to be considered stale
STALE_DAYS_THRESHOLD = 90

# Minimum verifier confidence to remain trusted over time
MIN_VERIFIER_CONFIDENCE = 0.70


# -------------------------------
# Core Logic
# -------------------------------

def is_stale(entry: Dict, now: datetime) -> bool:
    """
    Determine whether a memory entry is stale.
    """

    timestamp_str = entry["metadata"]["timestamp"]
    verifier_confidence = entry["verification"]["verifier_confidence"]

    try:
        timestamp = datetime.fromisoformat(timestamp_str)
    except ValueError:
        # Invalid timestamp → treat as stale
        return True

    age = now - timestamp

    if age > timedelta(days=STALE_DAYS_THRESHOLD):
        return True

    if verifier_confidence < MIN_VERIFIER_CONFIDENCE:
        return True

    return False


def load_memory_entries() -> List[Dict]:
    """
    Load structured memory entries from JSONL.
    """

    if not MEMORY_LOG_PATH.exists():
        logger.warning("Memory log not found")
        return []

    entries = []
    with open(MEMORY_LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                logger.warning("Skipping malformed memory entry")

    return entries


def find_stale_memories() -> List[Dict]:
    """
    Identify all stale memory entries.
    """

    now = datetime.utcnow()
    entries = load_memory_entries()

    stale = []
    for entry in entries:
        if is_stale(entry, now):
            stale.append({
                "memory_id": entry.get("metadata", {}).get("session_id"),
                "timestamp": entry.get("metadata", {}).get("timestamp"),
                "verifier_confidence": entry["verification"]["verifier_confidence"],
            })

    return stale


# -------------------------------
# CLI Execution
# -------------------------------

if __name__ == "__main__":
    stale_entries = find_stale_memories()

    logger.info(
        "Stale memory check completed",
        extra={
            "total_stale": len(stale_entries)
        }
    )

    if stale_entries:
        print("⚠️  Stale Memory Entries Detected:\n")
        for s in stale_entries:
            print(
                f"- Memory ID: {s['memory_id']} | "
                f"Timestamp: {s['timestamp']} | "
                f"Verifier Confidence: {s['verifier_confidence']}"
            )
    else:
        print("✅ No stale memory entries found.")
