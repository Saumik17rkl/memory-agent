"""
Feedback Store

Purpose:
- Persist user feedback and HITL corrections
- Keep feedback SEPARATE from core memory entries
- Enable later analysis, audits, and learning signal extraction

This store does NOT:
- Modify existing memory entries
- Decide correctness
- Trigger re-solving
"""

from typing import Dict, Any
from pathlib import Path
import json
from datetime import datetime

from app.utils.logging import get_logger

logger = get_logger(__name__)


class FeedbackStore:
    """
    Handles storage of:
    - User feedback (correct / incorrect)
    - HITL corrections and approvals
    """

    def __init__(self, base_path: str = "storage/feedback_records"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

        self.user_feedback_file = self.base_path / "user_feedback.jsonl"
        self.hitl_feedback_file = self.base_path / "hitl_corrections.jsonl"

        # Ensure files exist
        self.user_feedback_file.touch(exist_ok=True)
        self.hitl_feedback_file.touch(exist_ok=True)

    # ----------------------------------
    # Public API
    # ----------------------------------

    def save(self, memory_id: str, feedback: Dict[str, Any]) -> None:
        """
        Save feedback related to a memory entry.

        This method auto-detects feedback type:
        - user feedback
        - HITL correction / approval
        """

        record = {
            "memory_id": memory_id,
            "timestamp": datetime.utcnow().isoformat(),
            "feedback": feedback,
        }

        if self._is_hitl_feedback(feedback):
            self._append(self.hitl_feedback_file, record)
            logger.info(
                "HITL feedback stored",
                extra={"memory_id": memory_id},
            )
        else:
            self._append(self.user_feedback_file, record)
            logger.info(
                "User feedback stored",
                extra={"memory_id": memory_id},
            )

    # ----------------------------------
    # Internal helpers
    # ----------------------------------

    def _append(self, file_path: Path, record: Dict[str, Any]) -> None:
        """
        Append a single JSON record as a JSONL entry.
        """
        with file_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def _is_hitl_feedback(self, feedback: Dict[str, Any]) -> bool:
        """
        Heuristic to detect HITL feedback vs user feedback.

        HITL feedback usually contains:
        - action
        - corrected_solution
        - reviewer_id
        """

        hitl_keys = {"action", "corrected_solution", "reviewer_id"}
        return any(key in feedback for key in hitl_keys)
