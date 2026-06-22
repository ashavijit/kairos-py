from __future__ import annotations

from dataclasses import dataclass

from kairos.core.errors import ModuleCycleError
from kairos.modules.decorators import get_module_definition
from kairos.modules.definitions import ModuleDefinition
from kairos.modules.validation import validate_module_definition


@dataclass(frozen=True)
class ModuleGraph:
    """Validated Kairos module graph.

    Version: 0.1.0.
    """

    root_module: type[object]
    modules: tuple[type[object], ...]
    definitions: tuple[ModuleDefinition, ...]

    @property
    def controllers(self) -> tuple[type[object], ...]:
        """Return controllers declared by modules in load order.

        Version: 0.1.0.
        """

        return tuple(
            controller for definition in self.definitions for controller in definition.controllers
        )

    @property
    def middlewares(self) -> tuple[object, ...]:
        """Return HTTP middlewares declared by modules in load order.

        Version: 0.1.0.
        """

        return tuple(
            middleware for definition in self.definitions for middleware in definition.middlewares
        )

    @property
    def guards(self) -> tuple[object, ...]:
        """Return HTTP guards declared by modules in load order.

        Version: 0.1.0.
        """

        return tuple(guard for definition in self.definitions for guard in definition.guards)

    @property
    def filters(self) -> tuple[object, ...]:
        """Return HTTP exception filters declared by modules in load order.

        Version: 0.1.0.
        """

        return tuple(filter_ for definition in self.definitions for filter_ in definition.filters)

    @property
    def interceptors(self) -> tuple[object, ...]:
        """Return HTTP interceptors declared by modules in load order.

        Version: 0.1.0.
        """

        return tuple(
            interceptor
            for definition in self.definitions
            for interceptor in definition.interceptors
        )


def build_module_graph(root_module: type[object]) -> ModuleGraph:
    """Build a deterministic module graph from a root module.

    Version: 0.1.0.
    """

    ordered: list[type[object]] = []
    definitions: list[ModuleDefinition] = []
    visited: set[type[object]] = set()
    visiting: list[type[object]] = []

    def visit(module_class: type[object]) -> None:
        if module_class in visited:
            return
        if module_class in visiting:
            cycle = [*visiting[visiting.index(module_class) :], module_class]
            names = " -> ".join(module.__name__ for module in cycle)
            raise ModuleCycleError(
                f"Module import cycle detected: {names}. "
                "Remove the circular import or extract shared providers into another module."
            )

        definition = get_module_definition(module_class)
        validate_module_definition(definition)
        visiting.append(module_class)
        for imported_module in definition.imports:
            visit(imported_module)
        visiting.pop()
        visited.add(module_class)
        definitions.append(definition)
        ordered.append(module_class)

    visit(root_module)
    graph = ModuleGraph(
        root_module=root_module,
        modules=tuple(ordered),
        definitions=tuple(definitions),
    )
    return graph
