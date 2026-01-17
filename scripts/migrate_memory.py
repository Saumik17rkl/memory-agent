"""
Memory Migration Script

Purpose:
- Migrate structured memory entries between schema versions
- Preserve historical memory without retraining or re-solving
- Enable safe schema evolution over time

This script:
- Reads existing memory_entries.jsonl
- Applies version-specific transformations
- Writes migrated entries to a new file
- NEVER overwrites original data
"""

from pathlib import Path
from typing import Dict, List
import json
import copy
from datetime import datetime

from app.utils.logging import get_logger

logger = get_logger(__name__)


# -------------------------------
# Configuration
# -------------------------------

MEMORY_LOG_PATH = Path("storage/structured_logs/memory_entries.jsonl")
MIGRATED_LOG_PATH = Path("storage/structured_logs/memory_entries.migrated.jsonl")

# Supported migrations
SUPPORTED_MIGRATIONS = {
    "1.0": "migrate_v1_to_v2"
}

TARGET_VERSION = "2.0"


# -------------------------------
# Migration Functions
# -------------------------------

def migrate_v1_to_v2(entry: Dict) -> Dict:
    """
    Migration from schema v1.0 → v2.0

    Changes:
    - Ensure metadata.version exists
    - Add empty 'solution.explanation' if missing
    - Normalize verification.final_status
    """

    migrated = copy.deepcopy(entry)

    # Ensure metadata.version
    migrated.setdefault("metadata", {})
    migrated["metadata"]["version"] = TARGET_VERSION
    migrated["metadata"]["migrated_at"] = datetime.utcnow().isoformat()

    # Ensure explanation field exists
    migrated.setdefault("solution", {})
    migrated["solution"].setdefault("explanation", "")

    # Normalize final_status
    verification = migrated.get("verification", {})
    if verification.get("final_status") not in {"pass", "fail"}:
        verification["final_status"] = "fail"
    migrated["verification"] = verification

    return migrated


# -------------------------------
# Core Migration Logic
# -------------------------------

def load_memory_entries() -> List[Dict]:
    if not MEMORY_LOG_PATH.exists():
        raise FileNotFoundError("Memory log not found")

    entries = []
    with open(MEMORY_LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            entries.append(json.loads(line))
    return entries


def migrate_entries(entries: List[Dict]) -> List[Dict]:
    migrated_entries = []

    for entry in entries:
        version = entry.get("metadata", {}).get("version", "1.0")

        if version == TARGET_VERSION:
            migrated_entries.append(entry)
            continue

        if version not in SUPPORTED_MIGRATIONS:
            logger.warning(
                "Unsupported memory version, skipping",
                extra={"version": version}
            )
            continue

        migration_fn_name = SUPPORTED_MIGRATIONS[version]
        migration_fn = globals()[migration_fn_name]

        migrated = migration_fn(entry)
        migrated_entries.append(migrated)

    return migrated_entries


def write_migrated_entries(entries: List[Dict]):
    with open(MIGRATED_LOG_PATH, "w", encoding="utf-8") as f:
        for entry in entries:
            f.write(json.dumps(entry) + "\n")


# -------------------------------
# Entry Point
# -------------------------------

if __name__ == "__main__":
    print("\n🔄 Starting memory migration...\n")

    entries = load_memory_entries()
    migrated_entries = migrate_entries(entries)
    write_migrated_entries(migrated_entries)

    print(f"✅ Migration complete.")
    print(f"Original entries : {len(entries)}")
    print(f"Migrated entries : {len(migrated_entries)}")
    print(f"Output file     : {MIGRATED_LOG_PATH}\n")
