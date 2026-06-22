import asyncio
from typing import cast

from kairos import Module, provide
from kairos.auth import (
    ApiKey,
    ApiKeyAuthenticator,
    ApiKeyGuard,
    Principal,
    get_request_principal,
    require_permissions,
)
from kairos.http import Controller, Get, KairosASGIApp, Request, create_asgi_app
from kairos.http.types import ASGIMessage
from kairos.security import (
    CorsMiddleware,
    CorsPolicy,
    FixedWindowRateLimiter,
    RateLimitMiddleware,
    SecurityHeadersMiddleware,
    SecurityHeadersPolicy,
)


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
                "client": ("127.0.0.1", 50000),
            },
            receive,
            send,
        )
    )
    return messages


def test_security_headers_middleware_appends_headers() -> None:
    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(
        providers=[SecurityHeadersPolicy],
        middlewares=[SecurityHeadersMiddleware],
        controllers=[HealthController],
    )
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/health")
    headers = messages[0]["headers"]

    assert isinstance(headers, list)
    assert (b"x-frame-options", b"DENY") in headers
    assert (b"x-content-type-options", b"nosniff") in headers


def test_cors_middleware_handles_preflight_and_response_headers() -> None:
    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(
        providers=[
            provide(CorsPolicy, use_value=CorsPolicy(allow_origins=("https://app.example",)))
        ],
        middlewares=[CorsMiddleware],
        controllers=[HealthController],
    )
    class AppModule:
        pass

    app = create_asgi_app(AppModule)
    preflight = run_http(
        app,
        "OPTIONS",
        "/health",
        headers=[
            (b"origin", b"https://app.example"),
            (b"access-control-request-method", b"GET"),
        ],
    )
    response = run_http(
        app,
        "GET",
        "/health",
        headers=[(b"origin", b"https://app.example")],
    )

    assert preflight[0]["status"] == 204
    preflight_headers = cast(list[tuple[bytes, bytes]], preflight[0]["headers"])
    response_headers = cast(list[tuple[bytes, bytes]], response[0]["headers"])
    assert (b"access-control-allow-origin", b"https://app.example") in preflight_headers
    assert (b"access-control-allow-origin", b"https://app.example") in response_headers


def test_rate_limit_middleware_rejects_after_limit() -> None:
    @Controller("/limited")
    class LimitedController:
        @Get()
        def limited(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(
        providers=[
            provide(
                FixedWindowRateLimiter,
                use_value=FixedWindowRateLimiter(limit=1, window_seconds=60, clock=lambda: 1.0),
            )
        ],
        middlewares=[RateLimitMiddleware],
        controllers=[LimitedController],
    )
    class AppModule:
        pass

    app = create_asgi_app(AppModule)

    first = run_http(app, "GET", "/limited")
    second = run_http(app, "GET", "/limited")

    assert first[0]["status"] == 200
    assert second[0]["status"] == 429
    assert second[1]["body"] == b'{"detail":"Too Many Requests"}'


def test_api_key_guard_authenticates_and_exposes_principal() -> None:
    principal = Principal(id="service-account", permissions=("orders:read",))

    @Controller("/me")
    class MeController:
        @Get()
        def me(self, request: Request) -> dict[str, str | None]:
            authenticated = get_request_principal(request)
            return {"principal_id": None if authenticated is None else authenticated.id}

    @Module(
        providers=[
            provide(
                ApiKeyAuthenticator,
                use_value=ApiKeyAuthenticator((ApiKey("dev-key", principal),)),
            )
        ],
        guards=[ApiKeyGuard],
        controllers=[MeController],
    )
    class AppModule:
        pass

    app = create_asgi_app(AppModule)

    unauthorized = run_http(app, "GET", "/me")
    authorized = run_http(app, "GET", "/me", headers=[(b"x-api-key", b"dev-key")])

    assert unauthorized[0]["status"] == 401
    assert authorized[0]["status"] == 200
    assert authorized[1]["body"] == b'{"principal_id":"service-account"}'


def test_permission_guard_enforces_authenticated_principal_permissions() -> None:
    principal = Principal(id="service-account", permissions=("orders:read",))

    @Controller("/orders")
    class OrdersController:
        @Get()
        def list_orders(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(
        providers=[
            provide(
                ApiKeyAuthenticator,
                use_value=ApiKeyAuthenticator((ApiKey("dev-key", principal),)),
            )
        ],
        guards=[ApiKeyGuard, require_permissions("orders:read")],
        controllers=[OrdersController],
    )
    class AppModule:
        pass

    app = create_asgi_app(AppModule)

    missing = run_http(app, "GET", "/orders")
    allowed = run_http(app, "GET", "/orders", headers=[(b"x-api-key", b"dev-key")])

    assert missing[0]["status"] == 401
    assert allowed[0]["status"] == 200
