"""Centralized constants and magic-string definitions for the backend."""

from enum import Enum


class LogSeverity(str, Enum):
    TRACE = "TRACE"
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    FATAL = "FATAL"
    UNKNOWN = "UNKNOWN"


class CriticalEventType(str, Enum):
    EXCEPTION = "EXCEPTION"
    TIMEOUT = "TIMEOUT"
    CONNECTION_REFUSED = "CONNECTION_REFUSED"
    OUT_OF_MEMORY = "OUT_OF_MEMORY"
    HTTP_500 = "HTTP_500"
    HTTP_503 = "HTTP_503"
    DATABASE_ERROR = "DATABASE_ERROR"
    DEPLOYMENT_EVENT = "DEPLOYMENT_EVENT"
    CONFIGURATION_CHANGE = "CONFIGURATION_CHANGE"


class IncidentSeverity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class CommunicationAudience(str, Enum):
    """The stakeholder groups an incident is communicated to after the investigation."""

    CLIENT = "CLIENT"
    ENGINEERING = "ENGINEERING"
    EXECUTIVE = "EXECUTIVE"
    SUPPORT = "SUPPORT"
    STATUS_PAGE = "STATUS_PAGE"


SUPPORTED_FILE_EXTENSIONS = {".log", ".txt", ".json"}

# Regex fragments used by the log normalizer to detect critical events.
CRITICAL_EVENT_PATTERNS: dict[str, list[str]] = {
    CriticalEventType.EXCEPTION.value: [
        r"Exception",
        r"Traceback \(most recent call last\)",
        r"\bpanic:",
        r"Unhandled exception",
    ],
    CriticalEventType.TIMEOUT.value: [
        r"\btimeout\b",
        r"\btimed out\b",
        r"ETIMEDOUT",
    ],
    CriticalEventType.CONNECTION_REFUSED.value: [
        r"connection refused",
        r"ECONNREFUSED",
        r"could not connect",
    ],
    CriticalEventType.OUT_OF_MEMORY.value: [
        r"out of memory",
        r"OOM",
        r"OutOfMemoryError",
        r"memory limit exceeded",
    ],
    CriticalEventType.HTTP_500.value: [
        r"\b500\b.*(Internal Server Error)?",
        r"HTTP/1\.[01]\"\s+500",
        r"status=500",
    ],
    CriticalEventType.HTTP_503.value: [
        r"\b503\b.*(Service Unavailable)?",
        r"HTTP/1\.[01]\"\s+503",
        r"status=503",
    ],
    CriticalEventType.DATABASE_ERROR.value: [
        r"deadlock",
        r"database error",
        r"connection pool exhausted",
        r"too many connections",
        r"SQL(?:STATE)?\s*error",
    ],
    CriticalEventType.DEPLOYMENT_EVENT.value: [
        r"deploy(?:ment)? (started|completed|finished|rolled back)",
        r"release\s+v?\d+\.\d+",
        r"rolling update",
    ],
    CriticalEventType.CONFIGURATION_CHANGE.value: [
        r"config(?:uration)? (changed|updated|reloaded)",
        r"environment variable .* (set|changed)",
        r"feature flag .* (enabled|disabled)",
    ],
}

DEFAULT_OPENROUTER_MODEL = "anthropic/claude-sonnet-4.6"

MAX_LOG_ENTRIES_IN_PROMPT = 400
MAX_CRITICAL_EVENTS_IN_PROMPT = 150

# --- AI client / prompt tuning ---
OPENROUTER_CHAT_COMPLETIONS_PATH = "/chat/completions"
AI_COMPLETION_TEMPERATURE = 0.1
AI_MAX_OUTPUT_TOKENS = 16000

# Anthropic prompt caching (via OpenRouter) is only worth the extra request
# structure once the system prompt is long enough to benefit.
PROMPT_CACHE_TOKEN_THRESHOLD = 1000

# 429/500/502/503/529 are transient — safe to retry with backoff.
# 400/401/403/404 mean the request itself is wrong and must never be retried.
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 529}
NON_RETRYABLE_STATUS_CODES = {400, 401, 403, 404}

RETRY_BASE_DELAY_SECONDS = 0.5
RETRY_MAX_DELAY_SECONDS = 8.0

CIRCUIT_BREAKER_FAILURE_THRESHOLD = 5
CIRCUIT_BREAKER_RECOVERY_SECONDS = 30.0

# --- Stakeholder communication ---
# The executive brief is deliberately capped — leadership reads a screenful, not a report.
EXECUTIVE_COMMUNICATION_MAX_WORDS = 250

# Only the most relevant slices of the investigation are replayed into the
# communication prompt: it drafts messages from a finished report, and does not
# need the full raw timeline the investigation itself required.
MAX_TIMELINE_ENTRIES_IN_COMMUNICATION_PROMPT = 40
MAX_EVIDENCE_ITEMS_IN_COMMUNICATION_PROMPT = 15
