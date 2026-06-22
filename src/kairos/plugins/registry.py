from __future__ import annotations

from kairos.plugins.manifest import PluginManifest


class PluginRegistry:
    """Plugin manifest registry.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty plugin registry.

        Version: 0.1.0.
        """

        self._plugins: dict[str, PluginManifest] = {}

    def register(self, manifest: PluginManifest) -> None:
        """Register a plugin manifest.

        Version: 0.1.0.
        """

        if manifest.name in self._plugins:
            raise ValueError(f"Plugin {manifest.name!r} is already registered.")
        self._plugins[manifest.name] = manifest

    def get(self, name: str) -> PluginManifest | None:
        """Return a plugin manifest by name.

        Version: 0.1.0.
        """

        return self._plugins.get(name)

    def list(self) -> tuple[PluginManifest, ...]:
        """Return registered plugin manifests.

        Version: 0.1.0.
        """

        return tuple(self._plugins.values())
