"""A minimal in-process, per-key fixed-window rate limiter.

In-memory only — appropriate for a single-instance POC deployment. A
multi-instance deployment would need a shared store (e.g. Redis) instead.
"""

import time


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._windows: dict[str, tuple[float, int]] = {}

    def is_allowed(self, key: str) -> bool:
        now = time.monotonic()
        window_start, count = self._windows.get(key, (now, 0))

        if now - window_start >= self._window_seconds:
            self._windows[key] = (now, 1)
            return True

        if count >= self._max_requests:
            return False

        self._windows[key] = (window_start, count + 1)
        return True
