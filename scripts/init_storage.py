"""
Initialize Storage for Memory & Self-Learning Agent

Purpose:
- Create required directory structure
- Initialize empty FAISS index (if not present)
- Initialize metadata and log files
- Safe to run multiple times (idempotent)

This script MUST be run once before starting the service
on a fresh environment.
"""

from pathlib import Path
import json
import sys

try:
    import faiss
except ImportError:
    faiss = None


# -------------------------------
# Paths
# -------------------------------

BASE_STORAGE = Path("storage")

VECTOR_STORE_DIR = BASE_STORAGE / "vector_store"
STRUCTURED_LOGS_DIR = BASE_STORAGE / "structured_logs"
FEEDBACK_DIR = BASE_STORAGE / "feedback_records"
BACKUP_DIR = BASE_STORAGE / "backups" / "daily"

FAISS_INDEX_PATH = VECTOR_STORE_DIR / "index.faiss"
FAISS_METADATA_PATH = VECTOR_STORE_DIR / "metadata.json"

MEMORY_LOG_PATH = STRUCTURED_LOGS_DIR / "memory_entries.jsonl"
USER_FEEDBACK_PATH = FEEDBACK_DIR / "user_feedback.jsonl"
HITL_FEEDBACK_PATH = FEEDBACK_DIR / "hitl_corrections.jsonl"


# -------------------------------
# Helpers
# -------------------------------

def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def ensure_file(path: Path, default_content: str = ""):
    if not path.exists():
        path.write_text(default_content, encoding="utf-8")


# -------------------------------
# Initialization Logic
# -------------------------------

def init_directories():
    ensure_dir(VECTOR_STORE_DIR)
    ensure_dir(STRUCTURED_LOGS_DIR)
    ensure_dir(FEEDBACK_DIR)
    ensure_dir(BACKUP_DIR)


def init_faiss_index(dim: int = 384):
    if faiss is None:
        print("❌ FAISS not installed. Cannot initialize vector index.")
        sys.exit(1)

    if FAISS_INDEX_PATH.exists():
        print("✅ FAISS index already exists. Skipping.")
        return

    print("🔧 Creating empty FAISS index...")
    index = faiss.IndexFlatL2(dim)
    faiss.write_index(index, str(FAISS_INDEX_PATH))
    print("✅ FAISS index created.")


def init_metadata():
    ensure_file(FAISS_METADATA_PATH, json.dumps({}, indent=2))


def init_logs():
    ensure_file(MEMORY_LOG_PATH)
    ensure_file(USER_FEEDBACK_PATH)
    ensure_file(HITL_FEEDBACK_PATH)


# -------------------------------
# Entry Point
# -------------------------------

if __name__ == "__main__":
    print("\n🚀 Initializing Memory Agent Storage...\n")

    init_directories()
    init_faiss_index()
    init_metadata()
    init_logs()

    print("\n✅ Storage initialization complete.\n")
