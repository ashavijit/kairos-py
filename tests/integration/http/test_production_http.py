import asyncio

from kairos import Module
from kairos.http import (
    Controller,
    Get,
    HTTPException,
    KairosASGIApp,
    Request,
    Response,
    create_asgi_app,
)
from kairos.http.types import ASGIMessage


def run_http(
    app: KairosASGIApp,
    method: str,
    path: str,
    query_string: bytes = b"",
) -> list[ASGIMessage]:
    messages: list[ASGIMessage] = []

    async def receive() -> ASGIMessage:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: ASGIMessage) -> None:
        messages.append(message)

    asyncio.run(
        app(
            {"type": "http", "method": method, "path": path, "query_string": query_string},
            receive,
            send,
        )
    )
    return messages


def test_handler_can_receive_request_object() -> None:
    @Controller("/users")
    class UserController:
        @Get("/{user_id}")
        def get_user(self, request: Request, user_id: str) -> dict[str, object]:
            return {
                "user_id": user_id,
                "path_param": request.path_params["user_id"],
                "query": request.query_params["include"],
            }

    @Module(controllers=[UserController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/users/42", b"include=roles")

    assert messages[1]["body"] == b'{"user_id":"42","path_param":"42","query":"roles"}'


def test_handler_can_return_explicit_response() -> None:
    @Controller("/created")
    class CreatedController:
        @Get()
        def create(self) -> Response:
            return Response.json({"created": True}, status_code=201, headers={"x-kairos": "ok"})

    @Module(controllers=[CreatedController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/created")

    assert messages[0]["status"] == 201
    assert messages[0]["headers"] == [
        (b"content-type", b"application/json"),
        (b"x-kairos", b"ok"),
    ]


def test_http_exception_becomes_error_response() -> None:
    @Controller("/secure")
    class SecureController:
        @Get()
        def get_secure(self) -> object:
            raise HTTPException(403, "Forbidden")

    @Module(controllers=[SecureController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/secure")

    assert messages[0]["status"] == 403
    assert messages[1]["body"] == b'{"detail":"Forbidden"}'


def test_unhandled_exception_becomes_internal_server_error() -> None:
    @Controller("/broken")
    class BrokenController:
        @Get()
        def get_broken(self) -> object:
            raise RuntimeError("database offline")

    @Module(controllers=[BrokenController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/broken")

    assert messages[0]["status"] == 500
    assert messages[1]["body"] == b'{"detail":"Internal Server Error"}'


def test_lifespan_runs_startup_and_shutdown_hooks() -> None:
    events: list[str] = []

    class Service:
        async def on_startup(self) -> None:
            events.append("startup")

        async def on_shutdown(self) -> None:
            events.append("shutdown")

    @Controller("/health")
    class HealthController:
        def __init__(self, service: Service) -> None:
            self.service = service

        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(providers=[Service], controllers=[HealthController])
    class AppModule:
        pass

    app = create_asgi_app(AppModule)
    inbound: list[ASGIMessage] = [
        {"type": "lifespan.startup"},
        {"type": "lifespan.shutdown"},
    ]
    outbound: list[ASGIMessage] = []

    async def receive() -> ASGIMessage:
        return inbound.pop(0)

    async def send(message: ASGIMessage) -> None:
        outbound.append(message)

    asyncio.run(app({"type": "lifespan"}, receive, send))

    assert outbound == [
        {"type": "lifespan.startup.complete"},
        {"type": "lifespan.shutdown.complete"},
    ]
    assert events == ["startup", "shutdown"]
