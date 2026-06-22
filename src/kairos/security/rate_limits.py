from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from threading import Lock
from time import time
from typing import Protocol

from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response


@dataclass(frozen=True, slots=True)
class RateLimitDecision:
    """Rate limit decision.

    Version: 0.1.0.
    """

    allowed: bool
    remaining: int
    limit: int
    reset_after_seconds: int


class RateLimitStore(Protocol):
    """Atomic fixed-window rate limit store.

    Example:
        ```python
        from kairos.security import InMemoryRateLimitStore

        store = InMemoryRateLimitStore()
        count = store.increment("client-1", window=100, window_seconds=60)
        ```

    Version: 0.1.0.
    """

    def increment(self, key: str, *, window: int, window_seconds: int) -> int:
        """Increment a key for the current window and return the new count.

        Version: 0.1.0.
        """
        ...


class RedisRateLimitClient(Protocol):
    """Redis client protocol required by `RedisRateLimitStore`.

    Version: 0.1.0.
    """

    def incr(self, key: str) -> int:
        """Atomically increment a Redis key.

        Version: 0.1.0.
        """
        ...

    def expire(self, key: str, seconds: int) -> object:
        """Set Redis key expiration in seconds.

        Version: 0.1.0.
        """
        ...


class InMemoryRateLimitStore:
    """Thread-safe in-memory fixed-window rate limit store.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an in-memory rate limit store.

        Version: 0.1.0.
        """

        self._lock = Lock()
        self._buckets: dict[tuple[str, int], int] = {}

    def increment(self, key: str, *, window: int, window_seconds: int) -> int:
        """Increment a key in the current fixed window.

        Version: 0.1.0.
        """

        del window_seconds
        bucket = (key, window)
        with self._lock:
            count = self._buckets.get(bucket, 0) + 1
            self._buckets[bucket] = count
            self._buckets.pop((key, window - 2), None)
            return count


class RedisRateLimitStore:
    """Redis-backed fixed-window rate limit store for distributed deployments.

    Example:
        ```python
        from kairos import Module, provide
        from kairos.security import FixedWindowRateLimiter, RedisRateLimitStore

        redis_store = RedisRateLimitStore(redis_client)

        @Module(
            providers=[
                provide(
                    FixedWindowRateLimiter,
                    use_value=FixedWindowRateLimiter(
                        limit=100,
                        window_seconds=60,
                        store=redis_store,
                    ),
                )
            ],
        )
        class AppModule:
            pass
        ```

    Version: 0.1.0.
    """

    def __init__(
        self,
        client: RedisRateLimitClient,
        *,
        prefix: str = "kairos:rate-limit",
    ) -> None:
        """Create a Redis-backed rate limit store.

        Version: 0.1.0.
        """

        self._client = client
        self._prefix = prefix

    def increment(self, key: str, *, window: int, window_seconds: int) -> int:
        """Increment a distributed Redis bucket.

        Version: 0.1.0.
        """

        redis_key = f"{self._prefix}:{key}:{window}"
        count = self._client.incr(redis_key)
        if count == 1:
            self._client.expire(redis_key, window_seconds + 1)
        return count


class FixedWindowRateLimiter:
    """In-memory fixed-window rate limiter.

    Example:
        ```python
        from kairos.security import FixedWindowRateLimiter

        limiter = FixedWindowRateLimiter(limit=100, window_seconds=60)
        decision = limiter.check("client-1")
        ```

    Version: 0.1.0.
    """

    def __init__(
        self,
        *,
        limit: int,
        window_seconds: int,
        clock: Callable[[], float] = time,
        store: RateLimitStore | None = None,
    ) -> None:
        """Create a fixed-window rate limiter.

        Version: 0.1.0.
        """

        self._limit = limit
        self._window_seconds = window_seconds
        self._clock = clock
        self._store = store or InMemoryRateLimitStore()

    def check(self, key: str) -> RateLimitDecision:
        """Consume one request from a key bucket.

        Version: 0.1.0.
        """

        now = self._clock()
        window = int(now // self._window_seconds)
        count = self._store.increment(
            key,
            window=window,
            window_seconds=self._window_seconds,
        )
        remaining = max(self._limit - count, 0)
        reset_at = (window + 1) * self._window_seconds
        reset_after = max(int(reset_at - now), 0)
        return RateLimitDecision(
            allowed=count <= self._limit,
            remaining=remaining,
            limit=self._limit,
            reset_after_seconds=reset_after,
        )


RateLimitKeyFunc = Callable[[Request], str]


class RateLimitMiddleware:
    """HTTP middleware that enforces a fixed-window rate limiter.

    Example:
        ```python
        from kairos import Module, provide
        from kairos.security import FixedWindowRateLimiter, RateLimitMiddleware

        @Module(
            providers=[
                provide(
                    FixedWindowRateLimiter,
                    use_value=FixedWindowRateLimiter(limit=100, window_seconds=60),
                )
            ],
            middlewares=[RateLimitMiddleware],
        )
        class AppModule:
            pass
        ```

    Version: 0.1.0.
    """

    def __init__(
        self,
        limiter: FixedWindowRateLimiter,
        key_func: RateLimitKeyFunc | None = None,
    ) -> None:
        """Create a rate limit middleware.

        Version: 0.1.0.
        """

        self._limiter = limiter
        self._key_func = key_func or _default_rate_limit_key

    async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
        """Reject requests after the configured limit is exceeded.

        Version: 0.1.0.
        """

        decision = self._limiter.check(self._key_func(request))
        if not decision.allowed:
            return Response.json(
                {"detail": "Too Many Requests"},
                status_code=429,
                headers=_rate_limit_headers(decision),
            )
        response = await call_next(request)
        for name, value in _rate_limit_headers(decision).items():
            response = response.with_header(name, value)
        return response


def _default_rate_limit_key(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",", 1)[0].strip()
    client = request.scope.get("client")
    if isinstance(client, tuple) and client and isinstance(client[0], str):
        return client[0]
    return "anonymous"


def _rate_limit_headers(decision: RateLimitDecision) -> dict[str, str]:
    headers = {
        "x-ratelimit-limit": str(decision.limit),
        "x-ratelimit-remaining": str(decision.remaining),
        "x-ratelimit-reset": str(decision.reset_after_seconds),
    }
    if not decision.allowed:
        headers["retry-after"] = str(decision.reset_after_seconds)
    return headers
