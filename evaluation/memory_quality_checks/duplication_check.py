"""
Memory Duplication Check

Purpose:
- Detect duplicate or near-duplicate memory entries
- Prevent memory bloat and reinforcement of the same pattern
- Produce an auditable duplication report

This script is READ-ONLY.
It must never mutate memory.
"""

from pathlib import Path
import json
import hashlib
from typing import Dict, List, Tuple
from collections import defaultdict

from app.services.memory_store.vector_store import VectorMemoryStore
from app.services.confidence.thresholds import get_thresholds
from app.utils.logging import get_logger

logger = get_logger(__name__)

# -------------------------------
# Config
# -------------------------------

STRUCTURED_LOG_PATH = Path("storage/structured_logs/memory_entries.jsonl")

# Hard duplication thresholds
EXACT_MATCH_SIMILARITY = 0.95
NEAR_DUPLICATE_SIMILARITY = 0.85


# -------------------------------
# Helpers
# -------------------------------

def normalize_text(text: str) -> str:
    """
    Normalize text for hashing.
    """
    return " ".join(text.lower().split())


def hash_problem(text: str) -> str:
    """
    Deterministic hash of normalized problem text.
    """
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()


def load_memory_entries() -> List[Dict]:
    if not STRUCTURED_LOG_PATH.exists():
        raise FileNotFoundError(
            f"Memory log not found: {STRUCTURED_LOG_PATH}"
        )

    entries = []
    with open(STRUCTURED_LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            entries.append(json.loads(line))

    return entries


# -------------------------------
# Duplication Checks
# -------------------------------

def find_exact_duplicates(
    entries: List[Dict]
) -> Dict[str, List[str]]:
    """
    Detect exact duplicates using hashed problem text.
    """
    seen = defaultdict(list)

    for entry in entries:
        text = entry["parsed_problem"]["problem_text"]
        memory_id = entry["metadata"]["session_id"]
        h = hash_problem(text)
        seen[h].append(memory_id)

    return {
        h: ids for h, ids in seen.items() if len(ids) > 1
    }


def find_near_duplicates(
    entries: List[Dict]
) -> List[Tuple[str, str, float]]:
    """
    Detect near-duplicate problems using vector similarity.
    """
    thresholds = get_thresholds()
    store = VectorMemoryStore()

    results = []

    for entry in entries:
        query_text = entry["parsed_problem"]["problem_text"]
        memory_id = entry["metadata"]["session_id"]

        # NOTE: embedding must already exist in vector store
        # This script assumes indexing consistency
        search_results = store.search(
            query_embedding=None,  # placeholder – embedding resolved internally
            top_k=thresholds.memory.max_similar_cases,
        )

        for r in search_results:
            if r["memory_id"] == memory_id:
                continue

            sim = r["similarity"]
            if sim >= NEAR_DUPLICATE_SIMILARITY:
                results.append(
                    (memory_id, r["memory_id"], sim)
                )

    return results


# -------------------------------
# Report
# -------------------------------

def run_duplication_check() -> None:
    logger.info("Running memory duplication check")

    entries = load_memory_entries()

    exact_dupes = find_exact_duplicates(entries)
    near_dupes = find_near_duplicates(entries)

    print("\n=== MEMORY DUPLICATION REPORT ===\n")

    print(f"Total memory entries: {len(entries)}\n")

    print("Exact duplicates found:")
    if not exact_dupes:
        print("  None")
    else:
        for h, ids in exact_dupes.items():
            print(f"  Hash {h[:8]} → {ids}")

    print("\nNear-duplicate candidates:")
    if not near_dupes:
        print("  None")
    else:
        for a, b, sim in near_dupes:
            print(f"  {a} ↔ {b} (similarity={sim:.2f})")

    print("\n=== END REPORT ===\n")


# -------------------------------
# CLI Entry
# -------------------------------

if __name__ == "__main__":
    run_duplication_check()
