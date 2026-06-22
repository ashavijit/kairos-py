from __future__ import annotations

import inspect
from collections.abc import Iterable
from typing import Protocol, cast

from kairos.di import Container
from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response, response_from_result


class Interceptor(Protocol):
    """HTTP interceptor callable.

    Version: 0.1.0.
    """

    def __call__(self, request: Request, call_next: RequestHandler) -> object:
        """Handle a request around the next route handler.

        Version: 0.1.0.
        """


def build_interceptor_stack(
    interceptors: Iterable[object],
    *,
    container: Container,
    endpoint: RequestHandler,
) -> RequestHandler:
    """Compile interceptor declarations into one request handler.

    Version: 0.1.0.
    """

    handler = endpoint
    for interceptor in reversed(tuple(interceptors)):
        interceptor_callable = _resolve_interceptor(interceptor, container)
        handler = _wrap_interceptor(interceptor_callable, handler)
    return handler


def _resolve_interceptor(interceptor: object, container: Container) -> Interceptor:
    if isinstance(interceptor, type) and not container.contains(interceptor):
        container.register(interceptor)
    if isinstance(interceptor, type):
        return cast(Interceptor, container.resolve(interceptor))
    if callable(interceptor):
        return cast(Interceptor, interceptor)
    raise TypeError(f"Invalid interceptor declaration: {interceptor!r}.")


def _wrap_interceptor(interceptor: Interceptor, next_handler: RequestHandler) -> RequestHandler:
    async def handler(request: Request) -> Response:
        result = interceptor(request, next_handler)
        if inspect.isawaitable(result):
            result = await result
        return response_from_result(result)

    return handler
