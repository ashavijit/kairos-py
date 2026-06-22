from __future__ import annotations

import pytest

from kairos import InvalidModuleError, Module, ModuleDefinition
from kairos.modules import get_module_definition


def test_module_decorator_attaches_definition() -> None:
    class Provider:
        pass

    class Controller:
        pass

    @Module(providers=[Provider], controllers=[Controller], exports=[Provider])
    class AppModule:
        pass

    definition = get_module_definition(AppModule)

    assert isinstance(definition, ModuleDefinition)
    assert definition.module is AppModule
    assert definition.providers == (Provider,)
    assert definition.controllers == (Controller,)
    assert definition.exports == (Provider,)


def test_get_module_definition_rejects_plain_class() -> None:
    class PlainClass:
        pass

    with pytest.raises(InvalidModuleError, match="Decorate the class with @Module"):
        get_module_definition(PlainClass)
