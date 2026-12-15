"""
Fixed-window rate limiting backed by Django's cache.

    limiter = RateLimiter(scope="contact", rate=RateLimit.parse("5/hour"))
    if not limiter.allow(client_ip(request)):
        ...
"""

from __future__ import annotations

from dataclasses import dataclass

from django.core.cache import cache

SECONDS_PER_PERIOD = {"second": 1, "minute": 60, "hour": 60 * 60, "day": 60 * 60 * 24}


@dataclass(frozen=True)
class RateLimit:
    max_requests: int
    window_seconds: int

    @classmethod
    def parse(cls, rate: str) -> RateLimit:
        """Read a rate written like "5/hour" or "30/minute"."""
        count, _, period = rate.partition("/")
        if period not in SECONDS_PER_PERIOD or not count.isdigit():
            raise ValueError(f"Invalid rate {rate!r}; expected e.g. '5/hour'.")
        return cls(max_requests=int(count), window_seconds=SECONDS_PER_PERIOD[period])


class RateLimiter:
    def __init__(self, scope: str, rate: RateLimit):
        self.scope = scope
        self.rate = rate

    def allow(self, identifier: str) -> bool:
        """Count one request from `identifier`; False once it is over the limit."""
        cache_key = f"rate-limit:{self.scope}:{identifier}"
        cache.add(cache_key, 0, timeout=self.rate.window_seconds)
        try:
            request_count = cache.incr(cache_key)
        except ValueError:
            # The window expired between add() and incr(): start a new one.
            cache.set(cache_key, 1, timeout=self.rate.window_seconds)
            request_count = 1
        return request_count <= self.rate.max_requests
