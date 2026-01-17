"""
Configuration thresholds for the Memory & Self-Learning Agent.

These thresholds control various confidence levels and operational parameters.
"""

# Minimum verifier confidence required to automatically accept a solution
MIN_VERIFIER_CONFIDENCE = 0.8  # 80% confidence

# Confidence level below which we should hard fail and request HITL
HARD_FAIL_CONFIDENCE = 0.2  # 20% confidence

# Minimum similarity score for memory retrieval
MIN_SIMILARITY_SCORE = 0.7

# Maximum number of similar memories to retrieve
MAX_RETRIEVAL_COUNT = 5

# Cache TTL in seconds
CACHE_TTL = 3600  # 1 hour

# Maximum number of retries for failed operations
MAX_RETRIES = 3

# Backoff factor for retries
RETRY_BACKOFF_FACTOR = 0.5  # seconds

# Maximum time to wait for a response (in seconds)
REQUEST_TIMEOUT = 30
