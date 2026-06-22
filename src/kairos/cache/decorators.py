from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import cast

from kairos.cache.keys import CacheKeyBuilder
from kairos.cache.policies import CachePolicy
from kairos.cache.stores import MemoryCacheStore


def cached[T](
    store: MemoryCacheStore,
    *,
    policy: CachePolicy | None = None,
    namespace: str = "function",
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Cache a synchronous function result.

    Version: 0.1.0.
    """

    key_builder = CacheKeyBuilder(namespace)
    resolved_policy = policy or CachePolicy()

    def decorate(function: Callable[..., T]) -> Callable[..., T]:
        @wraps(function)
        def wrapper(*args: object, **kwargs: object) -> T:
            key = key_builder.build(
                function.__module__,
                function.__qualname__,
                args,
                tuple(sorted(kwargs.items())),
            )
            cached_value = store.get(key)
            if cached_value is not None:
                return cast(T, cached_value)
            value = function(*args, **kwargs)
            store.set(key, value, ttl_seconds=resolved_policy.ttl_seconds)
            return value

        return wrapper

    return decorate
