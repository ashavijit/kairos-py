from __future__ import annotations

import inspect
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import get_type_hints, overload

from kairos.di.errors import (
    CircularDependencyError,
    DuplicateProviderError,
    MissingProviderError,
    ProviderConfigurationError,
)
from kairos.di.providers import (
    ProviderDefinition,
    ProviderScope,
    normalize_provider,
)
from kairos.modules.definitions import ModuleDefinition


@dataclass(frozen=True, slots=True)
class Dependency:
    token: object
    parameter_name: str


@dataclass(frozen=True, slots=True)
class CompiledProvider:
    token: object
    factory: Callable[..., object]
    dependencies: tuple[Dependency, ...]
    scope: ProviderScope


class Container:
    """Dependency injection container.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty dependency injection container.

        Version: 0.1.0.
        """

        self._providers: dict[object, CompiledProvider] = {}
        self._provider_order: list[object] = []
        self._singletons: dict[object, object] = {}

    @classmethod
    def from_modules(cls, definitions: Iterable[ModuleDefinition]) -> Container:
        """Create a container from module provider declarations.

        Version: 0.1.0.
        """

        container = cls()
        for definition in definitions:
            for provider in definition.providers:
                container.register(provider)
            for middleware in definition.middlewares:
                if isinstance(middleware, type) and not container.contains(middleware):
                    container.register(middleware)
            for guard in definition.guards:
                if isinstance(guard, type) and not container.contains(guard):
                    container.register(guard)
            for filter_ in definition.filters:
                if isinstance(filter_, type) and not container.contains(filter_):
                    container.register(filter_)
            for interceptor in definition.interceptors:
                if isinstance(interceptor, type) and not container.contains(interceptor):
                    container.register(interceptor)
            for controller in definition.controllers:
                if not container.contains(controller):
                    container.register(controller)
        return container

    def register(self, provider: object) -> None:
        """Register a provider.

        Version: 0.1.0.
        """

        definition = normalize_provider(provider)
        if definition.token in self._providers:
            raise DuplicateProviderError(
                f"Provider already registered for token {definition.token!r}."
            )
        self._provider_order.append(definition.token)
        self._providers[definition.token] = _compile_provider(definition)
        if definition.has_value:
            self._singletons[definition.token] = definition.value

    def override(self, provider: object) -> None:
        """Replace a provider for tests or controlled composition.

        Version: 0.1.0.
        """

        definition = normalize_provider(provider)
        if definition.token not in self._providers:
            self._provider_order.append(definition.token)
        self._providers[definition.token] = _compile_provider(definition)
        self._singletons.pop(definition.token, None)
        if definition.has_value:
            self._singletons[definition.token] = definition.value

    @overload
    def resolve[T](self, token: object, expected_type: type[T]) -> T: ...

    @overload
    def resolve(self, token: object, expected_type: None = None) -> object: ...

    def resolve[T](self, token: object, expected_type: type[T] | None = None) -> T | object:
        """Resolve a provider token.

        Version: 0.1.0.
        """

        resolved = self._resolve(token, ())
        if expected_type is not None and not isinstance(resolved, expected_type):
            raise MissingProviderError(
                f"Resolved token {token!r} but got {type(resolved).__name__}, "
                f"not {expected_type.__name__}."
            )
        return resolved

    def contains(self, token: object) -> bool:
        """Return whether a provider token is registered.

        Version: 0.1.0.
        """

        return token in self._providers

    def provider_tokens(self) -> tuple[object, ...]:
        """Return registered provider tokens in registration order.

        Version: 0.1.0.
        """

        return tuple(self._provider_order)

    def initialize_singletons(self) -> None:
        """Resolve every singleton provider in registration order.

        Version: 0.1.0.
        """

        for token in self._provider_order:
            provider = self._providers[token]
            if provider.scope is ProviderScope.SINGLETON:
                self._resolve(token, ())

    def singleton_instances(self) -> tuple[object, ...]:
        """Return singleton instances in registration order.

        Version: 0.1.0.
        """

        return tuple(
            self._singletons[token] for token in self._provider_order if token in self._singletons
        )

    def _resolve(self, token: object, stack: tuple[object, ...]) -> object:
        if token in self._singletons:
            return self._singletons[token]
        if token in stack:
            cycle = (*stack[stack.index(token) :], token)
            names = " -> ".join(_token_name(item) for item in cycle)
            raise CircularDependencyError(
                f"Dependency cycle detected: {names}. "
                "Break the cycle by extracting an interface or provider boundary."
            )

        provider = self._providers.get(token)
        if provider is None:
            raise MissingProviderError(
                f"No provider registered for token {_token_name(token)}. "
                "Add it to a module providers list or register it in the container."
            )

        next_stack = (*stack, token)
        dependencies = [
            self._resolve(dependency.token, next_stack) for dependency in provider.dependencies
        ]
        instance = provider.factory(*dependencies)
        if provider.scope is ProviderScope.SINGLETON:
            self._singletons[token] = instance
        return instance


def _compile_provider(definition: ProviderDefinition) -> CompiledProvider:
    if definition.has_value:
        return CompiledProvider(
            token=definition.token,
            factory=lambda: definition.value,
            dependencies=(),
            scope=ProviderScope.SINGLETON,
        )
    implementation = definition.implementation
    if implementation is None:
        raise ProviderConfigurationError(
            f"Provider for token {definition.token!r} does not define an implementation."
        )
    return CompiledProvider(
        token=definition.token,
        factory=implementation,
        dependencies=_compile_dependencies(implementation),
        scope=definition.scope,
    )


def _compile_dependencies(factory: Callable[..., object]) -> tuple[Dependency, ...]:
    target = factory.__init__ if inspect.isclass(factory) else factory
    signature = inspect.signature(target)
    type_hints = _type_hints(target)
    dependencies: list[Dependency] = []
    for parameter in signature.parameters.values():
        if parameter.name == "self":
            continue
        if parameter.kind in {
            inspect.Parameter.VAR_KEYWORD,
            inspect.Parameter.VAR_POSITIONAL,
        }:
            continue
        if parameter.default is not inspect.Parameter.empty:
            continue
        annotation = type_hints.get(parameter.name, parameter.annotation)
        if annotation is inspect.Parameter.empty:
            raise ProviderConfigurationError(
                f"Provider parameter '{parameter.name}' on {_callable_name(factory)} "
                "must have a type annotation."
            )
        if isinstance(annotation, str):
            raise ProviderConfigurationError(
                f"Provider parameter '{parameter.name}' on {_callable_name(factory)} "
                "uses an unresolved type annotation."
            )
        dependencies.append(Dependency(token=annotation, parameter_name=parameter.name))
    return tuple(dependencies)


def _type_hints(target: Callable[..., object]) -> dict[str, object]:
    try:
        return get_type_hints(target)
    except (NameError, TypeError):
        return {}


def _callable_name(factory: Callable[..., object]) -> str:
    return getattr(factory, "__name__", repr(factory))


def _token_name(token: object) -> str:
    return getattr(token, "__name__", repr(token))
