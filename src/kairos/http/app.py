from __future__ import annotations

import inspect
from dataclasses import dataclass

from kairos.core import KairosApplication
from kairos.http.controllers import build_http_router
from kairos.http.errors import HTTPException
from kairos.http.filters import (
    ExceptionFilter,
    apply_exception_filters,
    build_exception_filter_chain,
)
from kairos.http.guards import build_guarded_handler
from kairos.http.interceptors import build_interceptor_stack
from kairos.http.middleware import RequestHandler, build_middleware_stack
from kairos.http.request import Request
from kairos.http.response import Response, response_from_result
from kairos.http.router import RadixRouter
from kairos.http.types import ASGIReceive, ASGIScope, ASGISend


@dataclass(frozen=True, slots=True)
class KairosASGIApp:
    """ASGI adapter backed by the Kairos radix-tree router.

    Version: 0.1.0.
    """

    application: KairosApplication
    router: RadixRouter
    dispatch: RequestHandler
    exception_filters: tuple[ExceptionFilter, ...]

    async def __call__(self, scope: ASGIScope, receive: ASGIReceive, send: ASGISend) -> None:
        """Handle one ASGI connection.

        Version: 0.1.0.
        """

        scope_type = scope.get("type")
        if scope_type == "lifespan":
            await _handle_lifespan(self.application, receive, send)
            return
        if scope_type != "http":
            await _send_response(
                send,
                500,
                b"Unsupported ASGI scope",
                [(b"content-type", b"text/plain")],
            )
            return

        request = Request(scope=scope, receive=receive)
        try:
            response = await self.dispatch(request)
        except Exception as exc:
            response = await _response_from_exception(
                request=request,
                exc=exc,
                filters=self.exception_filters,
            )
        await _send_response_object(send=send, response=response)


def create_asgi_app(root_module: type[object]) -> KairosASGIApp:
    """Create an ASGI app from a Kairos root module.

    Version: 0.1.0.
    """

    application = KairosApplication.create(root_module)
    router = build_http_router(
        application.module_graph.controllers,
        container=application.container,
    )
    route_handler = build_interceptor_stack(
        application.module_graph.interceptors,
        container=application.container,
        endpoint=build_route_request_handler(router),
    )
    route_handler = build_guarded_handler(
        application.module_graph.guards,
        container=application.container,
        endpoint=route_handler,
    )
    return KairosASGIApp(
        application=application,
        router=router,
        dispatch=build_middleware_stack(
            application.module_graph.middlewares,
            container=application.container,
            endpoint=route_handler,
        ),
        exception_filters=build_exception_filter_chain(
            application.module_graph.filters,
            container=application.container,
        ),
    )


def build_route_request_handler(router: RadixRouter) -> RequestHandler:
    """Build a request handler backed by a radix router.

    Version: 0.1.0.
    """

    async def handle(request: Request) -> Response:
        route_match = router.match(request.method, request.path)
        if route_match is None:
            allowed_methods = router.allowed_methods(request.path)
            if allowed_methods:
                return Response.text(
                    "Method Not Allowed",
                    status_code=405,
                    headers={"allow": ", ".join(allowed_methods)},
                )
            return Response.json({"detail": "Not Found"}, status_code=404)

        request.path_params.update(route_match.params)
        result = route_match.endpoint(request, **route_match.params)
        if inspect.isawaitable(result):
            result = await result
        return response_from_result(result)

    return handle


async def _response_from_exception(
    *,
    request: Request,
    exc: Exception,
    filters: tuple[ExceptionFilter, ...],
) -> Response:
    filtered = await apply_exception_filters(filters, request=request, exc=exc)
    if filtered is not None:
        return filtered
    if isinstance(exc, HTTPException):
        return Response.json(
            {"detail": exc.detail},
            status_code=exc.status_code,
            headers=exc.headers,
        )
    return Response.json({"detail": "Internal Server Error"}, status_code=500)


async def _send_response(
    send: ASGISend,
    status: int,
    body: bytes,
    headers: list[tuple[bytes, bytes]],
) -> None:
    await send({"type": "http.response.start", "status": status, "headers": headers})
    await send({"type": "http.response.body", "body": body})


async def _send_response_object(*, send: ASGISend, response: Response) -> None:
    await _send_response(
        send,
        response.status_code,
        response.body,
        list(response.headers),
    )


async def _handle_lifespan(
    application: KairosApplication,
    receive: ASGIReceive,
    send: ASGISend,
) -> None:
    while True:
        message = await receive()
        message_type = message.get("type")
        if message_type == "lifespan.startup":
            try:
                await application.startup()
            except Exception as exc:
                await send({"type": "lifespan.startup.failed", "message": str(exc)})
                return
            await send({"type": "lifespan.startup.complete"})
        if message_type == "lifespan.shutdown":
            try:
                await application.shutdown()
            except Exception as exc:
                await send({"type": "lifespan.shutdown.failed", "message": str(exc)})
                return
            await send({"type": "lifespan.shutdown.complete"})
            return
