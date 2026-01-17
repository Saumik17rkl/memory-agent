"""
Purge Low-Confidence Memory Entries

Purpose:
- Remove memory entries that consistently fail verification
- Prevent low-quality memory from influencing future reasoning
- Keep memory store healthy over time

This script:
- Creates a backup BEFORE purging
- Removes entries below a strict confidence threshold
- Updates structured memory only (vector index must be rebuilt separately)

WARNING:
This is a DESTRUCTIVE operation.
Run only after review.
"""

from pathlib import Path
from typing import Dict, List
import json
import shutil
from datetime import datetime

from app.utils.logging import get_logger

logger = get_logger(__name__)


# -------------------------------
# Configuration
# -------------------------------

MEMORY_LOG_PATH = Path("storage/structured_logs/memory_entries.jsonl")
BACKUP_DIR = Path("storage/backups")
PURGE_THRESHOLD = 0.50   # verifier_confidence below this is purged


# -------------------------------
# Helpers
# -------------------------------

def load_memory_entries() -> List[Dict]:
    if not MEMORY_LOG_PATH.exists():
        raise FileNotFoundError("Memory log not found")

    entries = []
    with open(MEMORY_LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            entries.append(json.loads(line))
    return entries


def backup_memory_file() -> Path:
    """
    Create a timestamped backup of memory entries.
    """
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"memory_entries_backup_{timestamp}.jsonl"

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy(MEMORY_LOG_PATH, backup_path)

    logger.info(
        "Memory backup created",
        extra={"backup_path": str(backup_path)}
    )

    return backup_path


def should_purge(entry: Dict) -> bool:
    """
    Decide whether a memory entry should be purged.
    """
    verification = entry.get("verification", {})
    confidence = verification.get("verifier_confidence", 0.0)
    status = verification.get("final_status", "fail")

    return (
        confidence < PURGE_THRESHOLD
        or status == "fail"
    )


# -------------------------------
# Core Purge Logic
# -------------------------------

def purge_entries(entries: List[Dict]) -> List[Dict]:
    """
    Remove low-confidence entries.
    """
    kept = []
    purged = []

    for entry in entries:
        if should_purge(entry):
            purged.append(entry)
        else:
            kept.append(entry)

    logger.info(
        "Purge analysis completed",
        extra={
            "total_entries": len(entries),
            "kept": len(kept),
            "purged": len(purged),
        }
    )

    return kept, purged


def write_remaining_entries(entries: List[Dict]):
    """
    Overwrite memory log with remaining entries.
    """
    with open(MEMORY_LOG_PATH, "w", encoding="utf-8") as f:
        for entry in entries:
            f.write(json.dumps(entry) + "\n")


# -------------------------------
# Entry Point
# -------------------------------

if __name__ == "__main__":
    print("\n🧹 Starting low-confidence memory purge...\n")

    entries = load_memory_entries()
    backup_path = backup_memory_file()

    kept, purged = purge_entries(entries)
    write_remaining_entries(kept)

    print("✅ Purge complete.\n")
    print(f"Backup created at : {backup_path}")
    print(f"Total entries    : {len(entries)}")
    print(f"Purged entries   : {len(purged)}")
    print(f"Remaining        : {len(kept)}\n")

    if purged:
        print("⚠️  Purged Memory IDs:")
        for e in purged:
            print(
                f"- Session ID: {e.get('metadata', {}).get('session_id')} | "
                f"Confidence: {e.get('verification', {}).get('verifier_confidence')}"
            )
