import asyncio

from kairos import Module
from kairos.core import bootstrap_application, describe_application


def test_bootstrap_application_returns_application_with_diagnostics() -> None:
    class Service:
        pass

    class Controller:
        pass

    @Module(providers=[Service], controllers=[Controller])
    class AppModule:
        pass

    app = bootstrap_application(AppModule)
    diagnostics = describe_application(app)

    assert diagnostics.root_module == "AppModule"
    assert diagnostics.modules == ("AppModule",)
    assert diagnostics.providers == ("Service", "Controller")
    assert diagnostics.controllers == ("Controller",)
    assert diagnostics.started is False
    assert diagnostics.as_dict()["root_module"] == "AppModule"


def test_lifecycle_runs_startup_and_shutdown_hooks_in_order() -> None:
    events: list[str] = []

    class FirstService:
        async def on_startup(self) -> None:
            events.append("first:start")

        async def on_shutdown(self) -> None:
            events.append("first:stop")

    class SecondService:
        def on_startup(self) -> None:
            events.append("second:start")

        def on_shutdown(self) -> None:
            events.append("second:stop")

    @Module(providers=[FirstService, SecondService])
    class AppModule:
        pass

    app = bootstrap_application(AppModule)

    asyncio.run(app.startup())
    assert app.started is True

    asyncio.run(app.shutdown())
    assert app.started is False
    assert events == ["first:start", "second:start", "second:stop", "first:stop"]
