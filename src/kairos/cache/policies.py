from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CachePolicy:
    """Cache policy.

    Version: 0.1.0.
    """

    ttl_seconds: float | None = None
