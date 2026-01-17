"""
Memory Reuse Rate Evaluation

Purpose:
- Measure how often stored memory is reused during solving
- Distinguish between:
  - memory retrieved
  - memory actually reused (passed thresholds)
- Prevent fake claims like "memory exists" without usage

This script is OFFLINE evaluation only.
"""

from typing import Dict, List
from pathlib import Path
import json

from app.utils.logging import get_logger

logger = get_logger(__name__)


# -------------------------------
# Configuration
# -------------------------------

MEMORY_LOG_PATH = Path("storage/structured_logs/memory_entries.jsonl")


# -------------------------------
# Helpers
# -------------------------------

def load_memory_entries() -> List[Dict]:
    """
    Load all structured memory entries from disk.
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


def was_memory_reused(entry: Dict) -> bool:
    """
    Define what counts as actual memory reuse.

    Reuse means:
    - retrieval_success == true
    - verifier_confidence >= reuse-safe threshold (implicit via final_status)
    """

    retrieval = entry.get("retrieval", {})
    verification = entry.get("verification", {})

    return (
        retrieval.get("retrieval_success") is True
        and verification.get("final_status") == "pass"
    )


# -------------------------------
# Core Analysis
# -------------------------------

def compute_reuse_stats(entries: List[Dict]) -> Dict[str, float]:
    """
    Compute memory reuse statistics.
    """

    if not entries:
        return {
            "total_cases": 0,
            "retrieval_attempts": 0,
            "successful_reuse": 0,
            "reuse_rate": 0.0,
        }

    total_cases = len(entries)
    retrieval_attempts = 0
    successful_reuse = 0

    for entry in entries:
        if entry.get("retrieval", {}).get("retrieval_success") is True:
            retrieval_attempts += 1

        if was_memory_reused(entry):
            successful_reuse += 1

    reuse_rate = (
        successful_reuse / retrieval_attempts
        if retrieval_attempts > 0
        else 0.0
    )

    return {
        "total_cases": total_cases,
        "retrieval_attempts": retrieval_attempts,
        "successful_reuse": successful_reuse,
        "reuse_rate": reuse_rate,
    }


# -------------------------------
# CLI Execution
# -------------------------------

if __name__ == "__main__":
    entries = load_memory_entries()

    if not entries:
        print("❌ No memory entries found. Cannot compute reuse rate.")
        exit(1)

    stats = compute_reuse_stats(entries)

    logger.info(
        "Memory reuse rate computed",
        extra=stats
    )

    print("\n🔁 MEMORY REUSE REPORT\n")
    print(f"Total solved cases          : {stats['total_cases']}")
    print(f"Memory retrieval attempts   : {stats['retrieval_attempts']}")
    print(f"Successful memory reuse     : {stats['successful_reuse']}")
    print(f"Reuse rate (safe reuse)     : {stats['reuse_rate']:.2%}")
