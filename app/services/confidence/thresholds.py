"""
Centralized confidence thresholds for the Memory & Self-Learning Agent.

DO NOT hardcode confidence values anywhere else.
All confidence-based decisions must route through this module.
"""

from dataclasses import dataclass
from typing import Dict
import yaml
from pathlib import Path

# Confidence thresholds for memory operations
MEMORY_STORE_THRESHOLD = 0.8  # Minimum confidence to store a new memory
MEMORY_REUSE_THRESHOLD = 0.7  # Minimum confidence to reuse an existing memory


# -------------------------------
# Data model
# -------------------------------

@dataclass(frozen=True)
class MemoryThresholds:
    min_store_confidence: float
    min_reuse_confidence: float
    min_similarity_score: float
    max_similar_cases: int


@dataclass(frozen=True)
class VerifierThresholds:
    min_confidence_to_write: float
    hard_fail_confidence: float


@dataclass(frozen=True)
class HITLThresholds:
    verifier_confidence_threshold: float
    force_on_ambiguity: bool
    allow_manual_trigger: bool


@dataclass(frozen=True)
class CorrectionThresholds:
    apply_below_confidence: float
    max_rules_per_input: int


# -------------------------------
# Loader
# -------------------------------

class ThresholdConfig:
    """
    Loads thresholds from YAML and exposes them as typed objects.
    """

    def __init__(self, config_path: str = "app/config/thresholds.yaml"):
        self._config_path = Path(config_path)
        self._raw = self._load_yaml()

        self.memory = self._load_memory()
        self.verifier = self._load_verifier()
        self.hitl = self._load_hitl()
        self.corrections = self._load_corrections()

    def _load_yaml(self) -> Dict:
        if not self._config_path.exists():
            raise FileNotFoundError(
                f"Threshold config not found: {self._config_path}"
            )
        with open(self._config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def _load_memory(self) -> MemoryThresholds:
        cfg = self._raw["memory"]
        return MemoryThresholds(
            min_store_confidence=cfg["min_store_confidence"],
            min_reuse_confidence=cfg["min_reuse_confidence"],
            min_similarity_score=cfg["min_similarity_score"],
            max_similar_cases=cfg["max_similar_cases"],
        )

    def _load_verifier(self) -> VerifierThresholds:
        cfg = self._raw["verifier"]
        return VerifierThresholds(
            min_confidence_to_write=cfg["min_confidence_to_write"],
            hard_fail_confidence=cfg["hard_fail_confidence"],
        )

    def _load_hitl(self) -> HITLThresholds:
        cfg = self._raw["hitl"]
        return HITLThresholds(
            verifier_confidence_threshold=cfg["verifier_confidence_threshold"],
            force_on_ambiguity=cfg["force_on_ambiguity"],
            allow_manual_trigger=cfg["allow_manual_trigger"],
        )

    def _load_corrections(self) -> CorrectionThresholds:
        cfg = self._raw["correction_rules"]
        return CorrectionThresholds(
            apply_below_confidence=cfg["apply_below_confidence"],
            max_rules_per_input=cfg["max_rules_per_input"],
        )


# -------------------------------
# Singleton accessor
# -------------------------------

_thresholds: ThresholdConfig | None = None


def get_thresholds() -> ThresholdConfig:
    """
    Global accessor.
    Ensures thresholds are loaded once per process.
    """
    global _thresholds
    if _thresholds is None:
        _thresholds = ThresholdConfig()
    return _thresholds
