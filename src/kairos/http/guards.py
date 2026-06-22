from __future__ import annotations

import inspect
from collections.abc import Awaitable, Iterable
from typing import Protocol, cast

from kairos.di import Container
from kairos.http.errors import HTTPException
from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response

GuardResult = bool | Awaitable[bool]


class Guard(Protocol):
    """HTTP guard callable.

    Version: 0.1.0.
    """

    def __call__(self, request: Request) -> GuardResult: ...


def build_guarded_handler(
    guards: Iterable[object],
    *,
    container: Container,
    endpoint: RequestHandler,
) -> RequestHandler:
    """Compile guard declarations around a request handler.

    Version: 0.1.0.
    """

    resolved_guards = tuple(_resolve_guard(guard, container) for guard in guards)
    if not resolved_guards:
        return endpoint

    async def handler(request: Request) -> Response:
        for guard in resolved_guards:
            allowed = guard(request)
            if inspect.isawaitable(allowed):
                allowed = await allowed
            if not allowed:
                raise HTTPException(403, "Forbidden")
        return await endpoint(request)

    return handler


def _resolve_guard(guard: object, container: Container) -> Guard:
    if isinstance(guard, type) and not container.contains(guard):
        container.register(guard)
    if isinstance(guard, type):
        return cast(Guard, container.resolve(guard))
    if callable(guard):
        return cast(Guard, guard)
    raise TypeError(f"Invalid guard declaration: {guard!r}.")
