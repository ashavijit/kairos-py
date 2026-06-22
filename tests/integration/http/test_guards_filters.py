import asyncio

from kairos import Module
from kairos.http import (
    Controller,
    Get,
    HTTPException,
    KairosASGIApp,
    Request,
    Response,
    UseFilters,
    UseGuards,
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


def test_module_guard_blocks_all_routes() -> None:
    def deny(_: Request) -> bool:
        return False

    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(guards=[deny], controllers=[HealthController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/health")

    assert messages[0]["status"] == 403
    assert messages[1]["body"] == b'{"detail":"Forbidden"}'


def test_controller_guard_blocks_controller_routes() -> None:
    class DenyGuard:
        def __call__(self, request: Request) -> bool:
            return False

    @UseGuards(DenyGuard)
    @Controller("/admin")
    class AdminController:
        @Get()
        def dashboard(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(guards=[], controllers=[AdminController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/admin")

    assert messages[0]["status"] == 403


def test_route_guard_allows_specific_route() -> None:
    def allow(_: Request) -> bool:
        return True

    @Controller("/reports")
    class ReportsController:
        @UseGuards(allow)
        @Get()
        def list_reports(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(controllers=[ReportsController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/reports")

    assert messages[0]["status"] == 200
    assert messages[1]["body"] == b'{"status":"ok"}'


def test_module_exception_filter_maps_unhandled_exception() -> None:
    def exception_filter(_: Request, exc: Exception) -> Response | None:
        if isinstance(exc, RuntimeError):
            return Response.json({"error": "mapped"}, status_code=503)
        return None

    @Controller("/broken")
    class BrokenController:
        @Get()
        def broken(self) -> object:
            raise RuntimeError("offline")

    @Module(filters=[exception_filter], controllers=[BrokenController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/broken")

    assert messages[0]["status"] == 503
    assert messages[1]["body"] == b'{"error":"mapped"}'


def test_route_exception_filter_overrides_http_exception() -> None:
    def route_filter(_: Request, exc: Exception) -> Response | None:
        if isinstance(exc, HTTPException):
            return Response.json({"error": "route-filtered"}, status_code=418)
        return None

    @Controller("/secure")
    class SecureController:
        @UseFilters(route_filter)
        @Get()
        def secure(self) -> object:
            raise HTTPException(401, "Unauthorized")

    @Module(controllers=[SecureController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/secure")

    assert messages[0]["status"] == 418
    assert messages[1]["body"] == b'{"error":"route-filtered"}'
