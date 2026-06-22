from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class InjectionToken[T]:
    """Typed dependency injection token.

    Version: 0.1.0.
    """

    name: str
