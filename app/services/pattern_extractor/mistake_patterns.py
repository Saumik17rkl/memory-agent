"""
Mistake Pattern Extractor

Purpose:
- Capture common mathematical and reasoning mistakes
- Learn from verifier failures and HITL corrections
- Surface warnings to the Solver and Verifier agents

IMPORTANT:
- This module NEVER blocks execution
- It only provides cautionary signals
"""

from typing import Dict, List, Any
from collections import Counter


class MistakePatternExtractor:
    """
    Extracts reusable mistake patterns from past failed or corrected solutions.
    """

    def __init__(self):
        # In-memory cache (can be backed by structured store later)
        self._mistake_counter = Counter()

    # -------------------------------
    # Public API
    # -------------------------------

    def ingest_verifier_issues(
        self,
        issues: List[str],
        topic: str
    ) -> None:
        """
        Store mistakes flagged by the Verifier Agent.
        """
        for issue in issues:
            key = self._normalize_issue(issue, topic)
            self._mistake_counter[key] += 1

    def ingest_hitl_corrections(
        self,
        human_reason: str,
        topic: str
    ) -> None:
        """
        Store mistakes explicitly corrected by a human.
        """
        if not human_reason:
            return

        key = self._normalize_issue(human_reason, topic)
        self._mistake_counter[key] += 2  # Human correction = stronger signal

    def get_common_mistakes(
        self,
        topic: str,
        min_occurrences: int = 2
    ) -> List[str]:
        """
        Return frequently observed mistake patterns for a topic.
        """
        results = []
        for key, count in self._mistake_counter.items():
            if count < min_occurrences:
                continue

            mistake_topic, description = key.split("::", 1)
            if mistake_topic == topic:
                results.append(description)

        return results

    # -------------------------------
    # Internal Helpers
    # -------------------------------

    @staticmethod
    def _normalize_issue(issue: str, topic: str) -> str:
        """
        Normalize issues to avoid duplicate patterns.
        """
        normalized = issue.strip().lower()

        # Collapse similar wording
        replacements = {
            "forgot": "missing",
            "did not": "missing",
            "incorrectly": "incorrect",
            "wrongly": "incorrect",
            "assumed": "assumption"
        }

        for k, v in replacements.items():
            normalized = normalized.replace(k, v)

        return f"{topic}::{normalized}"
