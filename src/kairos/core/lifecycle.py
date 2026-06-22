from __future__ import annotations

import inspect
from collections.abc import Iterable


async def run_lifecycle_hook(
    instances: Iterable[object],
    hook_name: str,
    *,
    reverse: bool = False,
) -> None:
    """Run one lifecycle hook across provider instances.

    Version: 0.1.0.
    """

    ordered = tuple(instances)
    if reverse:
        ordered = tuple(reversed(ordered))
    for instance in ordered:
        await call_lifecycle_hook(instance, hook_name)


async def call_lifecycle_hook(instance: object, hook_name: str) -> None:
    """Call one lifecycle hook when it exists.

    Version: 0.1.0.
    """

    hook = getattr(instance, hook_name, None)
    if not callable(hook):
        return
    result = hook()
    if inspect.isawaitable(result):
        await result
