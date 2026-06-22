from __future__ import annotations

from kairos.di.providers import ProviderDefinition, ProviderFactory, ProviderScope, provide


def override_value(token: object, value: object) -> ProviderDefinition:
    """Create a value provider override.

    Version: 0.1.0.
    """

    return provide(token, use_value=value)


def override_class(
    token: object,
    implementation: type[object],
    *,
    scope: ProviderScope = ProviderScope.SINGLETON,
) -> ProviderDefinition:
    """Create a class provider override.

    Version: 0.1.0.
    """

    return provide(token, use_class=implementation, scope=scope)


def override_factory(
    token: object,
    factory: ProviderFactory,
    *,
    scope: ProviderScope = ProviderScope.SINGLETON,
) -> ProviderDefinition:
    """Create a factory provider override.

    Version: 0.1.0.
    """

    return provide(token, use_factory=factory, scope=scope)
