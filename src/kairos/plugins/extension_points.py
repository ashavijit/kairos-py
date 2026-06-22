from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ExtensionPoint:
    """Plugin extension point.

    Version: 0.1.0.
    """

    name: str
    contract: str


class ExtensionRegistry:
    """Registry of extension point implementations.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty extension registry.

        Version: 0.1.0.
        """

        self._extensions: dict[str, list[object]] = defaultdict(list)

    def register(self, point: ExtensionPoint, implementation: object) -> None:
        """Register an extension implementation.

        Version: 0.1.0.
        """

        self._extensions[point.name].append(implementation)

    def implementations(self, point: ExtensionPoint) -> tuple[object, ...]:
        """Return implementations for an extension point.

        Version: 0.1.0.
        """

        return tuple(self._extensions.get(point.name, ()))
