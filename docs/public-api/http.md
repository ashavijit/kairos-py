# HTTP

Public API version: `0.1.0`.

The HTTP layer is an ASGI adapter backed by a method-partitioned radix tree router.

## Imports

```python
from kairos.http import (
    Controller,
    Get,
    Post,
    Request,
    Response,
    UseFilters,
    UseGuards,
    UseInterceptors,
    create_asgi_app,
)
```

## Minimal Controller

```python
from kairos import Module
from kairos.http import Controller, Get, create_asgi_app


@Controller("/health")
class HealthController:
    @Get()
    async def check(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(controllers=[HealthController])
class AppModule:
    pass


app = create_asgi_app(AppModule)
```

## Path Parameters And Request Access

```python
from kairos.http import Controller, Get, Request


@Controller("/orders")
class OrdersController:
    @Get("/{order_id}")
    def get_order(self, request: Request, order_id: str) -> dict[str, str]:
        return {
            "order_id": order_id,
            "trace": request.headers.get("x-request-id", "missing"),
        }
```

## Responses

Handlers may return `Response`, `dict`, `str`, `bytes`, or `None`.

```python
from kairos.http import Controller, Get, Response


@Controller("/reports")
class ReportsController:
    @Get("/json")
    def json_report(self) -> Response:
        return Response.json({"status": "ready"}, status_code=202)

    @Get("/text")
    def text_report(self) -> str:
        return "ready"
```

## Guards

Guards run before the route handler. Returning `False` raises an HTTP 403 response.

```python
from kairos.http import Controller, Get, Request, UseGuards


def require_api_key(request: Request) -> bool:
    return request.headers.get("x-api-key") == "dev"


@Controller("/admin")
class AdminController:
    @UseGuards(require_api_key)
    @Get()
    def dashboard(self) -> dict[str, str]:
        return {"status": "ok"}
```

## Filters

Exception filters map exceptions to responses.

```python
from kairos.http import Controller, Get, Request, Response, UseFilters


def runtime_filter(request: Request, exc: Exception) -> Response | None:
    if isinstance(exc, RuntimeError):
        return Response.json({"detail": "temporarily unavailable"}, status_code=503)
    return None


@Controller("/work")
class WorkController:
    @UseFilters(runtime_filter)
    @Get()
    def run(self) -> object:
        raise RuntimeError("offline")
```

## Interceptors

Interceptors wrap the handler and can add headers, timing, caching, or tracing.

```python
from kairos import Module
from kairos.http import Request, RequestHandler, Response


async def framework_header(request: Request, call_next: RequestHandler) -> Response:
    response = await call_next(request)
    return response.with_header("x-framework", "kairos")


@Module(interceptors=[framework_header])
class AppModule:
    pass
```

## Middleware

Middleware wraps the complete request dispatch path and can short-circuit before routing.

```python
from kairos import Module
from kairos.http import Request, RequestHandler, Response


async def auth_middleware(request: Request, call_next: RequestHandler) -> Response:
    if request.headers.get("authorization") != "Bearer dev":
        return Response.json({"detail": "Unauthorized"}, status_code=401)
    return await call_next(request)


@Module(middlewares=[auth_middleware])
class AppModule:
    pass
```

## Router

```python
from kairos.http import RadixRouter


router = RadixRouter()
router.add("GET", "/orders/{order_id}", lambda order_id: {"order_id": order_id})

match = router.match("GET", "/orders/42")
assert match is not None
assert match.params == {"order_id": "42"}
```

## Runtime Order

Request execution order is:

1. Middleware
2. Module guards
3. Module interceptors
4. Route/controller guards
5. Route/controller interceptors
6. Handler
7. Exception filters when exceptions are raised

## Public API

- `Controller`
- `Get`
- `Post`
- `Put`
- `Patch`
- `Delete`
- `UseGuards`
- `UseFilters`
- `UseInterceptors`
- `Request`
- `RequestHandler`
- `Middleware`
- `Guard`
- `ExceptionFilter`
- `Interceptor`
- `Response`
- `response_from_result`
- `RadixRouter`
- `RouteMatch`
- `KairosASGIApp`
- `create_asgi_app`
- `HTTPException`
- `DuplicateRouteError`
- `InvalidRouteError`
