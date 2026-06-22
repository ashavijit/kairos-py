from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PluginManifest:
    """Plugin manifest.

    Version: 0.1.0.
    """

    name: str
    version: str
    entrypoint: str
    capabilities: tuple[str, ...] = ()
