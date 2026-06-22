import pytest

from kairos import (
    CircularDependencyError,
    Container,
    DuplicateProviderError,
    InjectionToken,
    MissingProviderError,
    Module,
    ProviderConfigurationError,
    ProviderScope,
    provide,
)
from kairos.core import KairosApplication


class CycleFirst:
    def __init__(self, second: "CycleSecond") -> None:
        self.second = second


class CycleSecond:
    def __init__(self, first: CycleFirst) -> None:
        self.first = first


def test_container_resolves_constructor_dependencies() -> None:
    class Repository:
        pass

    class Service:
        def __init__(self, repository: Repository) -> None:
            self.repository = repository

    container = Container()
    container.register(Repository)
    container.register(Service)

    service = container.resolve(Service, Service)

    assert isinstance(service.repository, Repository)


def test_container_resolves_value_provider_by_token() -> None:
    token = InjectionToken[str]("database-url")
    container = Container()
    container.register(provide(token, use_value="postgresql://localhost/kairos"))

    assert container.resolve(token, str) == "postgresql://localhost/kairos"


def test_container_respects_transient_scope() -> None:
    class Service:
        pass

    container = Container()
    container.register(provide(Service, use_class=Service, scope=ProviderScope.TRANSIENT))

    first = container.resolve(Service)
    second = container.resolve(Service)

    assert first is not second


def test_container_defaults_to_singleton_scope() -> None:
    class Service:
        pass

    container = Container()
    container.register(Service)

    first = container.resolve(Service)
    second = container.resolve(Service)

    assert first is second


def test_container_rejects_duplicate_provider_tokens() -> None:
    class Service:
        pass

    container = Container()
    container.register(Service)

    with pytest.raises(DuplicateProviderError):
        container.register(Service)


def test_container_rejects_missing_provider() -> None:
    class Service:
        pass

    container = Container()

    with pytest.raises(MissingProviderError, match="No provider registered"):
        container.resolve(Service)


def test_container_rejects_unannotated_required_dependency() -> None:
    class Service:
        def __init__(
            self,
            repository,  # noqa: ANN001  # pyright: ignore[reportMissingParameterType, reportUnknownParameterType]
        ) -> None:
            self.repository = repository

    container = Container()

    with pytest.raises(ProviderConfigurationError, match="must have a type annotation"):
        container.register(Service)


def test_container_detects_dependency_cycles() -> None:
    container = Container()
    container.register(CycleFirst)
    container.register(CycleSecond)

    with pytest.raises(CircularDependencyError, match="Dependency cycle detected"):
        container.resolve(CycleFirst)


def test_application_container_loads_module_providers() -> None:
    class Repository:
        pass

    class Service:
        def __init__(self, repository: Repository) -> None:
            self.repository = repository

    @Module(providers=[Repository, Service])
    class AppModule:
        pass

    app = KairosApplication.create(AppModule)
    service = app.resolve(Service, Service)

    assert isinstance(service.repository, Repository)
