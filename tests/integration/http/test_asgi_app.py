from __future__ import annotations

import asyncio

from kairos import Module
from kairos.http import Controller, Get, create_asgi_app
from kairos.http.types import ASGIMessage


def test_asgi_app_serves_json_response_from_controller() -> None:
    @Controller("/health")
    class HealthController:
        @Get()
        async def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(controllers=[HealthController])
    class AppModule:
        pass

    app = create_asgi_app(AppModule)
    messages: list[ASGIMessage] = []

    async def receive() -> ASGIMessage:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: ASGIMessage) -> None:
        messages.append(message)

    asyncio.run(app({"type": "http", "method": "GET", "path": "/health"}, receive, send))

    assert messages == [
        {
            "type": "http.response.start",
            "status": 200,
            "headers": [(b"content-type", b"application/json")],
        },
        {"type": "http.response.body", "body": b'{"status":"ok"}'},
    ]


def test_asgi_app_returns_method_not_allowed() -> None:
    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(controllers=[HealthController])
    class AppModule:
        pass

    app = create_asgi_app(AppModule)
    messages: list[ASGIMessage] = []

    async def receive() -> ASGIMessage:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: ASGIMessage) -> None:
        messages.append(message)

    asyncio.run(app({"type": "http", "method": "POST", "path": "/health"}, receive, send))

    assert messages[0]["status"] == 405
    assert messages[0]["headers"] == [
        (b"content-type", b"text/plain; charset=utf-8"),
        (b"allow", b"GET"),
    ]
