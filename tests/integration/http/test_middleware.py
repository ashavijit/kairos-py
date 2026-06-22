import asyncio

from kairos import Module
from kairos.http import (
    Controller,
    Get,
    KairosASGIApp,
    Request,
    RequestHandler,
    Response,
    create_asgi_app,
)
from kairos.http.types import ASGIMessage


def run_http(
    app: KairosASGIApp,
    method: str,
    path: str,
    headers: list[tuple[bytes, bytes]] | None = None,
) -> list[ASGIMessage]:
    messages: list[ASGIMessage] = []

    async def receive() -> ASGIMessage:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: ASGIMessage) -> None:
        messages.append(message)

    asyncio.run(
        app(
            {
                "type": "http",
                "method": method,
                "path": path,
                "headers": headers or [],
            },
            receive,
            send,
        )
    )
    return messages


def test_function_middleware_can_short_circuit_request() -> None:
    async def auth_middleware(request: Request, call_next: RequestHandler) -> Response:
        if request.headers.get("authorization") != "Bearer test":
            return Response.json({"detail": "Unauthorized"}, status_code=401)
        return await call_next(request)

    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(middlewares=[auth_middleware], controllers=[HealthController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/health")

    assert messages[0]["status"] == 401
    assert messages[1]["body"] == b'{"detail":"Unauthorized"}'


def test_class_middleware_uses_dependency_injection_and_modifies_response() -> None:
    class HeaderService:
        def value(self) -> str:
            return "kairos"

    class HeaderMiddleware:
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
        middlewares=[HeaderMiddleware],
        controllers=[HealthController],
    )
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/health")
    headers = messages[0]["headers"]

    assert messages[0]["status"] == 200
    assert isinstance(headers, list)
    assert (b"x-framework", b"kairos") in headers


def test_middlewares_run_in_declared_order() -> None:
    events: list[str] = []

    async def first(request: Request, call_next: RequestHandler) -> Response:
        events.append("first:before")
        response = await call_next(request)
        events.append("first:after")
        return response

    async def second(request: Request, call_next: RequestHandler) -> Response:
        events.append("second:before")
        response = await call_next(request)
        events.append("second:after")
        return response

    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            events.append("handler")
            return {"status": "ok"}

    @Module(middlewares=[first, second], controllers=[HealthController])
    class AppModule:
        pass

    run_http(create_asgi_app(AppModule), "GET", "/health")

    assert events == [
        "first:before",
        "second:before",
        "handler",
        "second:after",
        "first:after",
    ]
