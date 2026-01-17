"""
Memory & Self-Learning Agent
Entry Point

Exposes:
- Read Memory (runtime reuse)
- Write Memory (post-verification / HITL)
- Similarity Search
- Health Check

Designed to run as:
- Standalone API
- Sidecar service for Part 4 (Solver / Verifier)
"""

from fastapi import FastAPI

from app.api import (
    health_router,
    read_memory_router,
    write_memory_router,
    similarity_search_router,
)
from app.utils.logging import get_logger


# -------------------------------
# Logger
# -------------------------------

logger = get_logger(__name__)


# -------------------------------
# App Initialization
# -------------------------------

app = FastAPI(
    title="Memory & Self-Learning Agent",
    description="Stores and retrieves verified problem-solving memory",
    version="1.0.0",
)


# -------------------------------
# Router Registration
# -------------------------------

app.include_router(health_router)
app.include_router(read_memory_router)
app.include_router(write_memory_router)
app.include_router(similarity_search_router)


# -------------------------------
# Root (Optional)
# -------------------------------

@app.get("/", tags=["system"])
def root():
    return {"message": "Memory & Self-Learning Agent is running"}


# -------------------------------
# Local Development Runner
# -------------------------------

if __name__ == "__main__":
    import uvicorn

    logger.info("Starting Memory & Self-Learning Agent")

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
