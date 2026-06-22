from __future__ import annotations

from dataclasses import dataclass

from kairos.modules.graph import ModuleGraph, build_module_graph
from kairos.modules.validation import validate_module_graph


@dataclass(frozen=True, slots=True)
class ModuleLoader:
    """Module graph loader.

    Version: 0.1.0.
    """

    def load(self, root_module: type[object]) -> ModuleGraph:
        """Load and validate a module graph.

        Version: 0.1.0.
        """

        graph = build_module_graph(root_module)
        validate_module_graph(graph.definitions)
        return graph


def load_module_graph(root_module: type[object]) -> ModuleGraph:
    """Load and validate a module graph.

    Version: 0.1.0.
    """

    return ModuleLoader().load(root_module)
