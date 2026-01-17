"""
Error Reduction Evaluation

Purpose:
- Measure whether memory reuse reduces solver/verifier errors over time
- Compare outcomes WITH memory vs WITHOUT memory
- Provide hard evidence that the Memory Agent improves reliability

This script is OFFLINE evaluation only.
It does NOT affect runtime behavior.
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
    Load all structured memory entries.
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


def is_error(entry: Dict) -> bool:
    """
    Define what counts as an error.
    """
    return (
        entry["verification"]["final_status"] == "fail"
        or entry["verification"]["verifier_confidence"] < 0.7
    )


# -------------------------------
# Core Analysis
# -------------------------------

def compute_error_rates(entries: List[Dict]) -> Dict[str, float]:
    """
    Compute error rates for:
    - memory-assisted cases
    - non-memory cases
    """

    with_memory = []
    without_memory = []

    for entry in entries:
        retrieval_used = entry["retrieval"]["retrieval_success"]

        if retrieval_used:
            with_memory.append(entry)
        else:
            without_memory.append(entry)

    def error_rate(group: List[Dict]) -> float:
        if not group:
            return 0.0
        errors = sum(is_error(e) for e in group)
        return errors / len(group)

    return {
        "with_memory_error_rate": error_rate(with_memory),
        "without_memory_error_rate": error_rate(without_memory),
        "total_with_memory": len(with_memory),
        "total_without_memory": len(without_memory),
    }


def compute_error_reduction(stats: Dict[str, float]) -> float:
    """
    Compute relative error reduction due to memory reuse.
    """

    baseline = stats["without_memory_error_rate"]
    improved = stats["with_memory_error_rate"]

    if baseline == 0:
        return 0.0

    return (baseline - improved) / baseline


# -------------------------------
# CLI Execution
# -------------------------------

if __name__ == "__main__":
    entries = load_memory_entries()

    if not entries:
        print("❌ No memory entries found. Cannot compute error reduction.")
        exit(1)

    stats = compute_error_rates(entries)
    reduction = compute_error_reduction(stats)

    logger.info(
        "Error reduction analysis completed",
        extra={
            "with_memory_error_rate": stats["with_memory_error_rate"],
            "without_memory_error_rate": stats["without_memory_error_rate"],
            "error_reduction": reduction,
        }
    )

    print("\n📉 ERROR REDUCTION REPORT\n")
    print(f"Total cases WITH memory    : {stats['total_with_memory']}")
    print(f"Total cases WITHOUT memory : {stats['total_without_memory']}\n")

    print(f"Error rate WITH memory     : {stats['with_memory_error_rate']:.2%}")
    print(f"Error rate WITHOUT memory  : {stats['without_memory_error_rate']:.2%}\n")

    print(f"✅ Relative Error Reduction : {reduction:.2%}")
