import asyncio
from collections.abc import Awaitable
from typing import cast

from kairos import Module
from kairos.http import Controller, Get, Response, create_asgi_app
from kairos.http.controllers import build_http_router


async def _await_response(awaitable: Awaitable[Response]) -> Response:
    return await awaitable


def test_controller_routes_compile_into_radix_router() -> None:
    @Controller("/users")
    class UserController:
        @Get("/{user_id}")
        def get_user(self, user_id: str) -> dict[str, str]:
            return {"user_id": user_id}

    router = build_http_router([UserController])
    route_match = router.match("GET", "/users/42")

    assert route_match is not None
    assert route_match.params == {"user_id": "42"}
    response = asyncio.run(
        _await_response(cast(Awaitable[Response], route_match.endpoint(**route_match.params)))
    )
    assert response.body == b'{"user_id":"42"}'


def test_create_asgi_app_compiles_controller_routes_from_modules() -> None:
    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Module(controllers=[HealthController])
    class AppModule:
        pass

    app = create_asgi_app(AppModule)

    assert app.router.match("GET", "/health") is not None


def test_create_asgi_app_resolves_controllers_with_dependency_injection() -> None:
    class HealthService:
        def check(self) -> dict[str, str]:
            return {"status": "ok"}

    @Controller("/health")
    class HealthController:
        def __init__(self, service: HealthService) -> None:
            self.service = service

        @Get()
        def check(self) -> dict[str, str]:
            return self.service.check()

    @Module(providers=[HealthService], controllers=[HealthController])
    class AppModule:
        pass

    app = create_asgi_app(AppModule)
    route_match = app.router.match("GET", "/health")

    assert route_match is not None
    response = asyncio.run(_await_response(cast(Awaitable[Response], route_match.endpoint())))
    assert response.body == b'{"status":"ok"}'
