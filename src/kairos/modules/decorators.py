from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TypeVar

from kairos.core._metadata import set_metadata
from kairos.core.errors import InvalidModuleError
from kairos.modules.definitions import ModuleDefinition

T = TypeVar("T", bound=type[object])


def Module(
    *,
    imports: Iterable[type[object]] | None = None,
    providers: Iterable[object] | None = None,
    controllers: Iterable[type[object]] | None = None,
    middlewares: Iterable[object] | None = None,
    guards: Iterable[object] | None = None,
    filters: Iterable[object] | None = None,
    interceptors: Iterable[object] | None = None,
    exports: Iterable[type[object]] | None = None,
) -> Callable[[T], T]:
    """Declare a class as a Kairos module.

    Version: 0.1.0.
    """

    def decorate(module_class: T) -> T:
        definition = ModuleDefinition(
            module=module_class,
            imports=tuple(imports or ()),
            providers=tuple(providers or ()),
            controllers=tuple(controllers or ()),
            middlewares=tuple(middlewares or ()),
            guards=tuple(guards or ()),
            filters=tuple(filters or ()),
            interceptors=tuple(interceptors or ()),
            exports=tuple(exports or ()),
        )
        set_metadata(module_class, "__kairos_module__", definition)
        return module_class

    return decorate


def get_module_definition(module_class: type[object]) -> ModuleDefinition:
    """Return the Kairos module definition for a decorated class.

    Version: 0.1.0.
    """

    definition = getattr(module_class, "__kairos_module__", None)
    if not isinstance(definition, ModuleDefinition):
        module_name = getattr(module_class, "__name__", repr(module_class))
        raise InvalidModuleError(
            f"{module_name} is not a Kairos module. "
            "Decorate the class with @Module(...) before bootstrapping it."
        )
    return definition
