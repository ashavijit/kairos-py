from __future__ import annotations

from collections.abc import Awaitable, Callable, MutableMapping

ASGIScope = MutableMapping[str, object]
ASGIMessage = dict[str, object]
ASGIReceive = Callable[[], Awaitable[ASGIMessage]]
ASGISend = Callable[[ASGIMessage], Awaitable[None]]

__all__ = ["ASGIMessage", "ASGIReceive", "ASGIScope", "ASGISend"]
