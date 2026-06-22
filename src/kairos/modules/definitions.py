from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleDefinition:
    """Immutable metadata for a Kairos module.

    Version: 0.1.0.
    """

    module: type[object]
    imports: tuple[type[object], ...]
    providers: tuple[object, ...]
    controllers: tuple[type[object], ...]
    middlewares: tuple[object, ...]
    guards: tuple[object, ...]
    filters: tuple[object, ...]
    interceptors: tuple[object, ...]
    exports: tuple[type[object], ...]
