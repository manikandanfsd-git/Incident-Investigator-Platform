import pytest

from app.core.circuit_breaker import CircuitBreaker, CircuitBreakerOpenError, CircuitState


def test_starts_closed_and_allows_calls():
    breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=10.0)
    assert breaker.state == CircuitState.CLOSED
    breaker.before_call()  # must not raise


def test_opens_after_failure_threshold_reached():
    breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=10.0)
    for _ in range(3):
        breaker.record_failure()
    assert breaker.state == CircuitState.OPEN


def test_rejects_calls_while_open():
    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout_seconds=1000.0)
    breaker.record_failure()
    with pytest.raises(CircuitBreakerOpenError):
        breaker.before_call()


def test_success_actually_resets_the_failure_count_not_just_the_state():
    breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=10.0)
    breaker.record_failure()
    breaker.record_failure()
    breaker.record_success()
    assert breaker.state == CircuitState.CLOSED

    breaker.record_failure()
    breaker.record_failure()
    assert breaker.state == CircuitState.CLOSED  # would be OPEN if the count hadn't reset


def test_transitions_to_half_open_after_recovery_window_elapses(monkeypatch):
    current_time = [1000.0]
    monkeypatch.setattr("app.core.circuit_breaker.time.monotonic", lambda: current_time[0])

    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout_seconds=30.0)
    breaker.record_failure()
    assert breaker.state == CircuitState.OPEN

    current_time[0] += 10.0  # still inside the recovery window
    with pytest.raises(CircuitBreakerOpenError):
        breaker.before_call()

    current_time[0] += 25.0  # now past the 30s window
    breaker.before_call()  # must not raise
    assert breaker.state == CircuitState.HALF_OPEN


def test_failure_in_half_open_reopens_immediately(monkeypatch):
    current_time = [1000.0]
    monkeypatch.setattr("app.core.circuit_breaker.time.monotonic", lambda: current_time[0])

    breaker = CircuitBreaker(failure_threshold=5, recovery_timeout_seconds=10.0)
    for _ in range(5):
        breaker.record_failure()
    assert breaker.state == CircuitState.OPEN

    current_time[0] += 15.0
    breaker.before_call()
    assert breaker.state == CircuitState.HALF_OPEN

    breaker.record_failure()
    assert breaker.state == CircuitState.OPEN
