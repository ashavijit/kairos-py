import asyncio
from collections.abc import Iterable
from typing import cast

import pytest

from kairos import InvalidModuleError, Module
from kairos.modules import load_module_graph


def test_load_module_graph_validates_exports() -> None:
    class Service:
        pass

    @Module(exports=[Service])
    class AppModule:
        pass

    with pytest.raises(InvalidModuleError, match="not declared as a provider"):
        load_module_graph(AppModule)


def test_load_module_graph_rejects_invalid_controller_declaration() -> None:
    controllers = cast(Iterable[type[object]], [object()])

    @Module(controllers=controllers)
    class AppModule:
        pass

    with pytest.raises(InvalidModuleError, match="controllers entries must be classes"):
        load_module_graph(AppModule)


def test_module_lifecycle_hooks_run_during_application_lifecycle() -> None:
    events: list[str] = []

    @Module()
    class AppModule:
        @staticmethod
        async def on_startup() -> None:
            events.append("module:start")

        @staticmethod
        def on_shutdown() -> None:
            events.append("module:stop")

    from kairos.core import bootstrap_application

    app = bootstrap_application(AppModule)

    asyncio.run(app.startup())
    asyncio.run(app.shutdown())

    assert events == ["module:start", "module:stop"]
