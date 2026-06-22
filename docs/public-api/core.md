# Core, Modules, And DI

Public API version: `0.1.0`.

Use these APIs to describe an application, build its module graph, and resolve dependencies.

## Imports

```python
from kairos import Module, bootstrap_application, describe_application
from kairos.di import InjectionToken, ProviderScope, provide
from kairos.modules import load_module_graph
```

## Define A Module

```python
from kairos import Module


class OrdersRepository:
    def count(self) -> int:
        return 42


class OrdersService:
    def __init__(self, repository: OrdersRepository) -> None:
        self.repository = repository

    def count(self) -> int:
        return self.repository.count()


@Module(providers=[OrdersRepository, OrdersService], exports=[OrdersService])
class OrdersModule:
    pass
```

## Bootstrap An Application

```python
from kairos import bootstrap_application, describe_application


app = bootstrap_application(OrdersModule)
service = app.resolve(OrdersService, OrdersService)

assert service.count() == 42

diagnostics = describe_application(app)
print(diagnostics.root_module)
print(diagnostics.providers)
```

## Explicit Providers

Use `provide()` when the DI token is not the same as the implementation class or when you need a fixed value.

```python
from kairos import Module, bootstrap_application, provide
from kairos.di import InjectionToken


DATABASE_URL = InjectionToken[str]("DATABASE_URL")


class Database:
    def __init__(self, url: str) -> None:
        self.url = url


def database_factory() -> Database:
    return Database("postgresql://localhost/orders")


@Module(
    providers=[
        provide(DATABASE_URL, use_value="postgresql://localhost/orders"),
        provide(Database, use_factory=database_factory),
    ]
)
class AppModule:
    pass


app = bootstrap_application(AppModule)
database = app.resolve(Database, Database)
```

## Lifecycle Hooks

Provider instances and module classes may expose `on_startup` and `on_shutdown`.

```python
from kairos import Module, bootstrap_application


class ConnectionPool:
    async def on_startup(self) -> None:
        self.connected = True

    async def on_shutdown(self) -> None:
        self.connected = False


@Module(providers=[ConnectionPool])
class AppModule:
    @staticmethod
    async def on_startup() -> None:
        print("module started")


app = bootstrap_application(AppModule)
```

## Failure Behavior

- Missing `@Module()` raises `InvalidModuleError`.
- Import cycles raise `ModuleCycleError`.
- Duplicate provider tokens raise `DuplicateProviderError`.
- Missing dependencies raise `MissingProviderError`.
- Constructor parameters without type annotations raise `ProviderConfigurationError`.

## Public API

- `KairosApplication`
- `bootstrap_application`
- `ApplicationDiagnostics`
- `describe_application`
- `RuntimeEnvironment`
- `detect_runtime`
- `Module`
- `ModuleDefinition`
- `ModuleGraph`
- `ModuleLoader`
- `load_module_graph`
- `validate_module_definition`
- `validate_module_graph`
- `Container`
- `InjectionToken`
- `ProviderDefinition`
- `ProviderScope`
- `provide`
- `override_value`
- `override_class`
- `override_factory`
