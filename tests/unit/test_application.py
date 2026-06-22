from __future__ import annotations

import pytest

from kairos import KairosApplication, Module, ModuleCycleError


def test_application_create_builds_deterministic_module_order() -> None:
    @Module()
    class SharedModule:
        pass

    @Module(imports=[SharedModule])
    class AppModule:
        pass

    app = KairosApplication.create(AppModule)

    assert app.root_module is AppModule
    assert app.modules == (SharedModule, AppModule)


def test_application_rejects_module_cycles() -> None:
    class FirstModule:
        pass

    @Module(imports=[FirstModule])
    class SecondModule:
        pass

    Module(imports=[SecondModule])(FirstModule)

    with pytest.raises(ModuleCycleError, match="Module import cycle detected"):
        KairosApplication.create(FirstModule)
