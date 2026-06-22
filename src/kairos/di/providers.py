from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

from kairos.di.errors import ProviderConfigurationError


class ProviderScope(Enum):
    """Provider lifecycle scope.

    Version: 0.1.0.
    """

    SINGLETON = "singleton"
    TRANSIENT = "transient"


class _Unset:
    pass


UNSET = _Unset()
ProviderFactory = Callable[..., object]


@dataclass(frozen=True, slots=True)
class ProviderDefinition:
    """Explicit dependency injection provider definition.

    Version: 0.1.0.
    """

    token: object
    implementation: ProviderFactory | None
    value: object | _Unset
    scope: ProviderScope

    @property
    def has_value(self) -> bool:
        """Return whether this provider uses a fixed value.

        Version: 0.1.0.
        """

        return not isinstance(self.value, _Unset)


ProviderSource = object


def provide(
    token: object,
    *,
    use_class: type[object] | None = None,
    use_factory: ProviderFactory | None = None,
    use_value: object | _Unset = UNSET,
    scope: ProviderScope = ProviderScope.SINGLETON,
) -> ProviderDefinition:
    """Create an explicit provider definition.

    Version: 0.1.0.
    """

    implementations = [
        use_class is not None,
        use_factory is not None,
        not isinstance(use_value, _Unset),
    ]
    if sum(implementations) != 1:
        raise ProviderConfigurationError(
            "Provider must define exactly one of use_class, use_factory, or use_value."
        )
    implementation = use_class or use_factory
    return ProviderDefinition(
        token=token,
        implementation=implementation,
        value=use_value,
        scope=ProviderScope.SINGLETON if not isinstance(use_value, _Unset) else scope,
    )


def normalize_provider(provider: object) -> ProviderDefinition:
    """Normalize a class or explicit provider definition.

    Version: 0.1.0.
    """

    if isinstance(provider, ProviderDefinition):
        return provider
    if isinstance(provider, type):
        return provide(provider, use_class=provider)
    raise ProviderConfigurationError(f"Unsupported provider declaration: {provider!r}.")
