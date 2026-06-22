from __future__ import annotations

from collections.abc import Iterable

from kairos.core.lifecycle import call_lifecycle_hook


async def start_plugins(plugins: Iterable[object]) -> None:
    """Run plugin startup hooks.

    Version: 0.1.0.
    """

    for plugin in plugins:
        await call_lifecycle_hook(plugin, "on_startup")


async def stop_plugins(plugins: Iterable[object]) -> None:
    """Run plugin shutdown hooks in reverse order.

    Version: 0.1.0.
    """

    for plugin in reversed(tuple(plugins)):
        await call_lifecycle_hook(plugin, "on_shutdown")
