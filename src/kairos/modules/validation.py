from __future__ import annotations

from collections.abc import Iterable

from kairos.core.errors import InvalidModuleError
from kairos.modules.definitions import ModuleDefinition


def validate_module_definition(definition: ModuleDefinition) -> None:
    """Validate one module definition.

    Version: 0.1.0.
    """

    _require_types("imports", definition.imports)
    _require_types("controllers", definition.controllers)
    _require_types("exports", definition.exports)
    _require_callables("middlewares", definition.middlewares)
    _require_callables("guards", definition.guards)
    _require_callables("filters", definition.filters)
    _require_callables("interceptors", definition.interceptors)


def validate_module_graph(definitions: Iterable[ModuleDefinition]) -> None:
    """Validate a loaded module graph.

    Version: 0.1.0.
    """

    definitions_by_module = {definition.module: definition for definition in definitions}
    for definition in definitions_by_module.values():
        _validate_exports(definition)


def _require_types(name: str, values: tuple[object, ...]) -> None:
    invalid = next((value for value in values if not isinstance(value, type)), None)
    if invalid is None:
        return
    raise InvalidModuleError(
        f"Module {name} entries must be classes, got {type(invalid).__name__}."
    )


def _require_callables(name: str, values: tuple[object, ...]) -> None:
    invalid = next((value for value in values if not callable(value)), None)
    if invalid is None:
        return
    raise InvalidModuleError(
        f"Module {name} entries must be callable, got {type(invalid).__name__}."
    )


def _validate_exports(definition: ModuleDefinition) -> None:
    provider_tokens = {
        provider if isinstance(provider, type) else getattr(provider, "token", None)
        for provider in definition.providers
    }
    for exported in definition.exports:
        if exported not in provider_tokens:
            raise InvalidModuleError(
                f"Module {definition.module.__name__} exports {exported.__name__}, "
                "but it is not declared as a provider."
            )
