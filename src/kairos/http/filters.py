from __future__ import annotations

import inspect
from collections.abc import Awaitable, Iterable
from typing import Protocol, cast

from kairos.di import Container
from kairos.http.request import Request
from kairos.http.response import Response, response_from_result

FilterResult = Response | object | Awaitable[Response | object | None] | None


class ExceptionFilter(Protocol):
    """HTTP exception filter callable.

    Version: 0.1.0.
    """

    def __call__(self, request: Request, exc: Exception) -> FilterResult:
        """Return a response for an exception or None to pass through.

        Version: 0.1.0.
        """


def build_exception_filter_chain(
    filters: Iterable[object],
    *,
    container: Container,
) -> tuple[ExceptionFilter, ...]:
    """Resolve exception filters in declaration order.

    Version: 0.1.0.
    """

    return tuple(_resolve_filter(filter_, container) for filter_ in filters)


async def apply_exception_filters(
    filters: Iterable[ExceptionFilter],
    *,
    request: Request,
    exc: Exception,
) -> Response | None:
    """Apply exception filters to an exception.

    Version: 0.1.0.
    """

    for filter_ in filters:
        result = filter_(request, exc)
        if inspect.isawaitable(result):
            result = await result
        if result is not None:
            return response_from_result(result)
    return None


def _resolve_filter(filter_: object, container: Container) -> ExceptionFilter:
    if isinstance(filter_, type) and not container.contains(filter_):
        container.register(filter_)
    if isinstance(filter_, type):
        return cast(ExceptionFilter, container.resolve(filter_))
    if callable(filter_):
        return cast(ExceptionFilter, filter_)
    raise TypeError(f"Invalid exception filter declaration: {filter_!r}.")
