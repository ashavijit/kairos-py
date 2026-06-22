from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Protocol

type EventHandler = Callable[[object], object | Awaitable[object]]


class HandlesEvent(Protocol):
    """Class-based event handler protocol.

    Version: 0.1.0.
    """

    def __call__(self, event: object) -> object | Awaitable[object]:
        """Handle one event.

        Version: 0.1.0.
        """
        ...
