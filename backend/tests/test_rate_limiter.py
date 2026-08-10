from app.core.rate_limiter import RateLimiter


def test_allows_requests_up_to_the_limit():
    limiter = RateLimiter(max_requests=3, window_seconds=60.0)
    assert limiter.is_allowed("1.2.3.4") is True
    assert limiter.is_allowed("1.2.3.4") is True
    assert limiter.is_allowed("1.2.3.4") is True


def test_rejects_once_the_limit_is_exceeded_within_the_window():
    limiter = RateLimiter(max_requests=2, window_seconds=60.0)
    assert limiter.is_allowed("1.2.3.4") is True
    assert limiter.is_allowed("1.2.3.4") is True
    assert limiter.is_allowed("1.2.3.4") is False


def test_different_keys_are_tracked_independently():
    limiter = RateLimiter(max_requests=1, window_seconds=60.0)
    assert limiter.is_allowed("1.2.3.4") is True
    assert limiter.is_allowed("5.6.7.8") is True
    assert limiter.is_allowed("1.2.3.4") is False
    assert limiter.is_allowed("5.6.7.8") is False


def test_allows_again_after_the_window_elapses(monkeypatch):
    current_time = [1000.0]
    monkeypatch.setattr("app.core.rate_limiter.time.monotonic", lambda: current_time[0])

    limiter = RateLimiter(max_requests=1, window_seconds=60.0)
    assert limiter.is_allowed("1.2.3.4") is True
    assert limiter.is_allowed("1.2.3.4") is False

    current_time[0] += 61.0
    assert limiter.is_allowed("1.2.3.4") is True
