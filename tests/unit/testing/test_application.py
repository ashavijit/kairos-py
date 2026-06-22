import asyncio
from collections.abc import Awaitable
from typing import cast

from kairos import Module, provide
from kairos.http import Controller, Get, Response
from kairos.testing import create_test_application, override_value


async def _await_response(awaitable: Awaitable[Response]) -> Response:
    return await awaitable


def test_test_application_overrides_providers() -> None:
    class Service:
        def value(self) -> str:
            return "real"

    class FakeService(Service):
        def value(self) -> str:
            return "fake"

    @Module(providers=[Service])
    class AppModule:
        pass

    test_app = create_test_application(
        AppModule,
        provider_overrides=[override_value(Service, FakeService())],
    )

    assert test_app.resolve(Service, Service).value() == "fake"


def test_test_application_asgi_uses_overrides() -> None:
    class Service:
        def value(self) -> dict[str, str]:
            return {"value": "real"}

    class FakeService(Service):
        def value(self) -> dict[str, str]:
            return {"value": "fake"}

    @Controller("/value")
    class ValueController:
        def __init__(self, service: Service) -> None:
            self.service = service

        @Get()
        def get_value(self) -> dict[str, str]:
            return self.service.value()

    @Module(providers=[Service], controllers=[ValueController])
    class AppModule:
        pass

    test_app = create_test_application(
        AppModule,
        provider_overrides=[provide(Service, use_value=FakeService())],
    )
    route_match = test_app.asgi().router.match("GET", "/value")

    assert route_match is not None
    response = asyncio.run(_await_response(cast(Awaitable[Response], route_match.endpoint())))
    assert response.body == b'{"value":"fake"}'
