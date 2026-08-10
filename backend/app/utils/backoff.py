"""Exponential backoff with jitter. Jitter is required, not optional — fixed
delays across many clients retrying simultaneously cause a thundering herd
against a recovering upstream."""

import random


def compute_backoff_delay_seconds(attempt: int, base_delay_seconds: float, max_delay_seconds: float) -> float:
    exponential = base_delay_seconds * (2 ** (attempt - 1))
    capped = min(exponential, max_delay_seconds)
    return random.uniform(0, capped)
