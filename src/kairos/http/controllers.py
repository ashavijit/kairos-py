from __future__ import annotations

import inspect
from collections.abc import Iterable

from kairos.di import Container
from kairos.http.decorators import (
    get_controller_definition,
    get_filter_definitions,
    get_guard_definitions,
    get_interceptor_definitions,
    get_route_definitions,
)
from kairos.http.filters import apply_exception_filters, build_exception_filter_chain
from kairos.http.guards import build_guarded_handler
from kairos.http.interceptors import build_interceptor_stack
from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response, response_from_result
from kairos.http.router import RadixRouter, RouteEndpoint


def build_http_router(
    controllers: Iterable[type[object]],
    *,
    container: Container | None = None,
) -> RadixRouter:
    """Compile controller routes into a radix-tree router.

    Version: 0.1.0.
    """

    router = RadixRouter()
    for controller_type in controllers:
        controller_definition = get_controller_definition(controller_type)
        controller_guards = get_guard_definitions(controller_type)
        controller_filters = get_filter_definitions(controller_type)
        controller_interceptors = get_interceptor_definitions(controller_type)
        controller_instance = (
            container.resolve(controller_type)
            if container is not None and container.contains(controller_type)
            else controller_type()
        )
        for member_name in dir(controller_instance):
            member = getattr(controller_instance, member_name)
            if not callable(member):
                continue
            route_definitions = get_route_definitions(member)
            if not route_definitions:
                continue
            endpoint = _compile_endpoint(
                member,
                guards=(*controller_guards, *get_guard_definitions(member)),
                filters=(*controller_filters, *get_filter_definitions(member)),
                interceptors=(
                    *controller_interceptors,
                    *get_interceptor_definitions(member),
                ),
                container=container,
            )
            for route_definition in route_definitions:
                router.add(
                    route_definition.method,
                    _join_paths(controller_definition.prefix, route_definition.path),
                    endpoint,
                )
    return router


def _join_paths(prefix: str, path: str) -> str:
    joined = f"/{prefix.strip('/')}/{path.strip('/')}".rstrip("/")
    return joined or "/"


def _compile_endpoint(
    member: RouteEndpoint,
    *,
    guards: tuple[object, ...],
    filters: tuple[object, ...],
    interceptors: tuple[object, ...],
    container: Container | None,
) -> RouteEndpoint:
    signature = inspect.signature(member)
    accepts_request = any(
        parameter.name == "request" or parameter.annotation is Request
        for parameter in signature.parameters.values()
    )

    async def execute(request: Request) -> Response:
        if accepts_request:
            result = member(request, **request.path_params)
        else:
            result = member(**request.path_params)
        if inspect.isawaitable(result):
            result = await result
        return response_from_result(result)

    request_handler: RequestHandler = execute
    if container is not None:
        request_handler = build_interceptor_stack(
            interceptors,
            container=container,
            endpoint=request_handler,
        )
        exception_filters = build_exception_filter_chain(filters, container=container)
        if exception_filters:
            filtered_handler = request_handler

            async def filtered(request: Request) -> Response:
                try:
                    return await filtered_handler(request)
                except Exception as exc:
                    filtered = await apply_exception_filters(
                        exception_filters,
                        request=request,
                        exc=exc,
                    )
                    if filtered is not None:
                        return filtered
                    raise

            request_handler = filtered
        request_handler = build_guarded_handler(
            guards,
            container=container,
            endpoint=request_handler,
        )

    async def endpoint(request: Request | None = None, **path_params: str) -> Response:
        if request is None:
            request = Request(
                scope={"type": "http", "method": "GET", "path": "/"},
                receive=_empty_receive,
            )
        request.path_params.update(path_params)
        return await request_handler(request)

    return endpoint


async def _empty_receive() -> dict[str, object]:
    return {"type": "http.request", "body": b"", "more_body": False}
