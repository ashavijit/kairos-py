from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable, Iterable
from typing import Protocol, cast

from kairos.di import Container
from kairos.http.request import Request
from kairos.http.response import Response, response_from_result

RequestHandler = Callable[[Request], Awaitable[Response]]


class Middleware(Protocol):
    """HTTP middleware callable.

    Version: 0.1.0.
    """

    def __call__(self, request: Request, call_next: RequestHandler) -> object:
        """Handle a request before or after the next handler.

        Version: 0.1.0.
        """


def build_middleware_stack(
    middlewares: Iterable[object],
    *,
    container: Container,
    endpoint: RequestHandler,
) -> RequestHandler:
    """Compile module middleware declarations into one request handler.

    Version: 0.1.0.
    """

    handler = endpoint
    for middleware in reversed(tuple(middlewares)):
        middleware_callable = _resolve_middleware(middleware, container)
        handler = _wrap_middleware(middleware_callable, handler)
    return handler


def _resolve_middleware(middleware: object, container: Container) -> Middleware:
    if isinstance(middleware, type) and container.contains(middleware):
        return cast(Middleware, container.resolve(middleware))
    if callable(middleware):
        return cast(Middleware, middleware)
    raise TypeError(f"Invalid middleware declaration: {middleware!r}.")


def _wrap_middleware(middleware: Middleware, next_handler: RequestHandler) -> RequestHandler:
    async def handler(request: Request) -> Response:
        result = middleware(request, next_handler)
        if inspect.isawaitable(result):
            result = await result
        return response_from_result(result)

    return handler
