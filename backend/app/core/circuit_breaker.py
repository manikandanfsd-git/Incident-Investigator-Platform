"""A minimal in-process circuit breaker for wrapping calls to an unreliable
upstream (e.g. the OpenRouter API). Not distributed — appropriate for a
single-instance MVP deployment; a shared-state backend would be needed if
this service is ever run with multiple replicas.
"""

import time
from enum import Enum


class CircuitState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreakerOpenError(Exception):
    """Raised when a call is attempted while the breaker is open."""


class CircuitBreaker:
    def __init__(self, failure_threshold: int, recovery_timeout_seconds: float):
        self._failure_threshold = failure_threshold
        self._recovery_timeout_seconds = recovery_timeout_seconds
        self._failure_count = 0
        self._state = CircuitState.CLOSED
        self._opened_at: float | None = None

    @property
    def state(self) -> CircuitState:
        return self._state

    def before_call(self) -> None:
        if self._state != CircuitState.OPEN:
            return

        assert self._opened_at is not None
        if time.monotonic() - self._opened_at >= self._recovery_timeout_seconds:
            self._state = CircuitState.HALF_OPEN
            return

        raise CircuitBreakerOpenError(
            "Circuit breaker is open due to repeated upstream failures; "
            "rejecting call until the recovery window elapses."
        )

    def record_success(self) -> None:
        self._failure_count = 0
        self._opened_at = None
        self._state = CircuitState.CLOSED

    def record_failure(self) -> None:
        self._failure_count += 1
        if self._state == CircuitState.HALF_OPEN or self._failure_count >= self._failure_threshold:
            self._state = CircuitState.OPEN
            self._opened_at = time.monotonic()
