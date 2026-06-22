"""Module system public API.

Version: 0.1.0.
"""

from kairos.modules.decorators import Module, get_module_definition
from kairos.modules.definitions import ModuleDefinition
from kairos.modules.graph import ModuleGraph
from kairos.modules.lifecycle import run_module_lifecycle_hook
from kairos.modules.loader import ModuleLoader, load_module_graph
from kairos.modules.validation import validate_module_definition, validate_module_graph

__all__ = [
    "Module",
    "ModuleDefinition",
    "ModuleGraph",
    "ModuleLoader",
    "get_module_definition",
    "load_module_graph",
    "run_module_lifecycle_hook",
    "validate_module_definition",
    "validate_module_graph",
]
