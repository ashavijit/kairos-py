from __future__ import annotations

from dataclasses import dataclass, field
from typing import overload

from kairos.core.lifecycle import run_lifecycle_hook
from kairos.di import Container
from kairos.modules.graph import ModuleGraph
from kairos.modules.lifecycle import run_module_lifecycle_hook
from kairos.modules.loader import load_module_graph


@dataclass(slots=True)
class KairosApplication:
    """Bootstrapped Kairos application.

    Version: 0.1.0.
    """

    root_module: type[object]
    module_graph: ModuleGraph
    container: Container
    _started: bool = field(default=False, init=False)

    @classmethod
    def create(cls, root_module: type[object]) -> KairosApplication:
        """Create a Kairos application from a root module.

        Version: 0.1.0.
        """

        module_graph = load_module_graph(root_module)
        return cls(
            root_module=root_module,
            module_graph=module_graph,
            container=Container.from_modules(module_graph.definitions),
        )

    @property
    def modules(self) -> tuple[type[object], ...]:
        """Return modules in deterministic load order.

        Version: 0.1.0.
        """

        return self.module_graph.modules

    @property
    def started(self) -> bool:
        """Return whether the application startup lifecycle has completed.

        Version: 0.1.0.
        """

        return self._started

    @overload
    def resolve[T](self, token: object, expected_type: type[T]) -> T: ...

    @overload
    def resolve(self, token: object, expected_type: None = None) -> object: ...

    def resolve[T](self, token: object, expected_type: type[T] | None = None) -> T | object:
        """Resolve a dependency from the application container.

        Version: 0.1.0.
        """

        return self.container.resolve(token, expected_type)

    async def startup(self) -> None:
        """Start the application and run provider startup hooks.

        Version: 0.1.0.
        """

        if self._started:
            return
        await run_module_lifecycle_hook(self.modules, "on_startup")
        self.container.initialize_singletons()
        await run_lifecycle_hook(self.container.singleton_instances(), "on_startup")
        self._started = True

    async def shutdown(self) -> None:
        """Stop the application and run provider shutdown hooks.

        Version: 0.1.0.
        """

        if not self._started:
            return
        await run_lifecycle_hook(
            self.container.singleton_instances(),
            "on_shutdown",
            reverse=True,
        )
        await run_module_lifecycle_hook(self.modules, "on_shutdown", reverse=True)
        self._started = False
