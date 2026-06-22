from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from time import time


@dataclass(frozen=True, slots=True)
class CacheEntry:
    """Cache entry value.

    Version: 0.1.0.
    """

    value: object
    expires_at: float | None


class MemoryCacheStore:
    """In-memory cache store.

    Version: 0.1.0.
    """

    def __init__(self, clock: Callable[[], float] = time) -> None:
        """Create an in-memory cache store.

        Version: 0.1.0.
        """

        self._clock = clock
        self._entries: dict[str, CacheEntry] = {}

    def get(self, key: str) -> object | None:
        """Return a cached value when present and unexpired.

        Version: 0.1.0.
        """

        entry = self._entries.get(key)
        if entry is None:
            return None
        if entry.expires_at is not None and entry.expires_at <= self._clock():
            self._entries.pop(key, None)
            return None
        return entry.value

    def set(self, key: str, value: object, *, ttl_seconds: float | None = None) -> None:
        """Set a cached value.

        Version: 0.1.0.
        """

        expires_at = None if ttl_seconds is None else self._clock() + ttl_seconds
        self._entries[key] = CacheEntry(value=value, expires_at=expires_at)

    def delete(self, key: str) -> None:
        """Delete a cached value.

        Version: 0.1.0.
        """

        self._entries.pop(key, None)
