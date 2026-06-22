import asyncio

from kairos import Module
from kairos.http import (
    Controller,
    Get,
    KairosASGIApp,
    Request,
    RequestHandler,
    Response,
    UseFilters,
    UseInterceptors,
    create_asgi_app,
)
from kairos.http.types import ASGIMessage


def run_http(app: KairosASGIApp, method: str, path: str) -> list[ASGIMessage]:
    messages: list[ASGIMessage] = []

    async def receive() -> ASGIMessage:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: ASGIMessage) -> None:
        messages.append(message)

    asyncio.run(app({"type": "http", "method": method, "path": path}, receive, send))
    return messages


def test_module_interceptor_uses_dependency_injection_and_modifies_response() -> None:
    class HeaderService:
        def value(self) -> str:
            return "kairos"

    class HeaderInterceptor:
        def __init__(self, service: HeaderService) -> None:
            self.service = service

        async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
            response = await call_next(request)
            return response.with_header("x-framework", self.service.value())

    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(
        providers=[HeaderService],
        interceptors=[HeaderInterceptor],
        controllers=[HealthController],
    )
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/health")
    headers = messages[0]["headers"]

    assert messages[0]["status"] == 200
    assert isinstance(headers, list)
    assert (b"x-framework", b"kairos") in headers


def test_controller_and_route_interceptors_run_in_declared_order() -> None:
    events: list[str] = []

    async def controller_interceptor(request: Request, call_next: RequestHandler) -> Response:
        events.append("controller:before")
        response = await call_next(request)
        events.append("controller:after")
        return response

    async def route_interceptor(request: Request, call_next: RequestHandler) -> Response:
        events.append("route:before")
        response = await call_next(request)
        events.append("route:after")
        return response

    @UseInterceptors(controller_interceptor)
    @Controller("/reports")
    class ReportsController:
        @UseInterceptors(route_interceptor)
        @Get()
        def list_reports(self) -> dict[str, str]:
            events.append("handler")
            return {"status": "ok"}

    @Module(controllers=[ReportsController])
    class AppModule:
        pass

    run_http(create_asgi_app(AppModule), "GET", "/reports")

    assert events == [
        "controller:before",
        "route:before",
        "handler",
        "route:after",
        "controller:after",
    ]


def test_interceptor_can_short_circuit_route_handler() -> None:
    events: list[str] = []

    def cache_interceptor(_: Request, call_next: RequestHandler) -> dict[str, str]:
        events.append("interceptor")
        return {"status": "cached"}

    @Controller("/cache")
    class CacheController:
        @UseInterceptors(cache_interceptor)
        @Get()
        def get_cached(self) -> dict[str, str]:
            events.append("handler")
            return {"status": "live"}

    @Module(controllers=[CacheController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/cache")

    assert events == ["interceptor"]
    assert messages[1]["body"] == b'{"status":"cached"}'


def test_route_exception_filter_maps_interceptor_failure() -> None:
    def route_filter(_: Request, exc: Exception) -> Response | None:
        if isinstance(exc, RuntimeError):
            return Response.json({"error": "intercepted"}, status_code=409)
        return None

    def broken_interceptor(_: Request, call_next: RequestHandler) -> Response:
        raise RuntimeError("offline")

    @Controller("/broken")
    class BrokenController:
        @UseFilters(route_filter)
        @UseInterceptors(broken_interceptor)
        @Get()
        def broken(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(controllers=[BrokenController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/broken")

    assert messages[0]["status"] == 409
    assert messages[1]["body"] == b'{"error":"intercepted"}'
