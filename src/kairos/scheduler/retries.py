from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """Retry policy.

    Version: 0.1.0.
    """

    attempts: int = 3


async def retry_async[T](
    operation: Callable[[], T | Awaitable[T]],
    policy: RetryPolicy | None = None,
) -> T:
    """Run an operation with retry attempts.

    Version: 0.1.0.
    """

    resolved_policy = policy or RetryPolicy()
    last_error: Exception | None = None
    for _ in range(resolved_policy.attempts):
        try:
            result = operation()
            if inspect.isawaitable(result):
                return await result
            return result
        except Exception as exc:
            last_error = exc
    if last_error is None:
        raise RuntimeError("Retry policy did not execute any attempts.")
    raise last_error
