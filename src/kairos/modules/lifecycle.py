from __future__ import annotations

from collections.abc import Iterable

from kairos.core.lifecycle import call_lifecycle_hook


async def run_module_lifecycle_hook(
    modules: Iterable[type[object]],
    hook_name: str,
    *,
    reverse: bool = False,
) -> None:
    """Run one lifecycle hook across module classes.

    Version: 0.1.0.
    """

    ordered = tuple(modules)
    if reverse:
        ordered = tuple(reversed(ordered))
    for module in ordered:
        await call_lifecycle_hook(module, hook_name)
