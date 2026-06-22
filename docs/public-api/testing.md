# Testing

Public API version: `0.1.0`.

Testing APIs provide provider overrides and an in-process ASGI HTTP client.

## Imports

```python
from kairos.testing import (
    HTTPTestClient,
    assert_json,
    assert_status,
    create_http_test_client,
    create_test_application,
    override_value,
)
```

## Override Providers

```python
from kairos import Module
from kairos.testing import create_test_application, override_value


class OrdersService:
    def count(self) -> int:
        return 1


class FakeOrdersService(OrdersService):
    def count(self) -> int:
        return 99


@Module(providers=[OrdersService])
class AppModule:
    pass


test_app = create_test_application(
    AppModule,
    provider_overrides=[override_value(OrdersService, FakeOrdersService())],
)

service = test_app.resolve(OrdersService, OrdersService)
assert service.count() == 99
```

## HTTP Test Client

```python
from kairos import Module
from kairos.http import Controller, Get
from kairos.testing import assert_json, assert_status, create_http_test_client


@Controller("/health")
class HealthController:
    @Get()
    def check(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(controllers=[HealthController])
class AppModule:
    pass


client = create_http_test_client(AppModule)
response = client.get("/health")

assert_status(response, 200)
assert_json(response, {"status": "ok"})
```

## Response Helpers

```python
response = client.get("/health")

body = response.json()
content_type = response.header("content-type")
text = response.text()
```

## Public API

- `TestApplication`
- `create_test_application`
- `HTTPTestClient`
- `HTTPTestResponse`
- `create_http_test_client`
- `create_application_fixture`
- `assert_status`
- `assert_json`
- `override_value`
