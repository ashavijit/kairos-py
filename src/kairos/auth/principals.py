from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Principal:
    """Authenticated actor.

    Version: 0.1.0.
    """

    id: str
    roles: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()
    anonymous: bool = False


ANONYMOUS_PRINCIPAL = Principal(id="anonymous", anonymous=True)
