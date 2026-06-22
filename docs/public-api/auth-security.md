# Auth And Security

Public API version: `0.1.0`.

Auth APIs are framework primitives. Cryptographic verification and full OAuth/OIDC flows
belong in production adapters that can depend on specialized libraries.

## Principals And Permissions

```python
from kairos.auth import Principal, require_permission


principal = Principal(id="user-1", roles=("admin",), permissions=("orders:read",))

require_permission(principal, "orders:read")
```

## API Keys

```python
from kairos.auth import ApiKey, ApiKeyAuthenticator, Principal


principal = Principal(id="service-account", permissions=("*",))
authenticator = ApiKeyAuthenticator((ApiKey("dev-key", principal),))

authenticated = authenticator.authenticate("dev-key")
```

## OAuth2 And JWT Helpers

```python
from kairos.auth import extract_bearer_token, verify_hs256_jwt


token = extract_bearer_token("Bearer eyJhbGciOiJIUzI1NiJ9...")
if token is not None:
    claims = verify_hs256_jwt(token, "shared-secret", audience="orders-api")
```

## OIDC Discovery

```python
from kairos.auth import fetch_openid_configuration


metadata = fetch_openid_configuration("https://issuer.example", timeout=2.0)
jwks_uri = metadata.jwks_uri
```

## Security Headers And CORS

```python
from kairos.security import CorsPolicy, SecurityHeadersPolicy


headers = SecurityHeadersPolicy().headers()
cors = CorsPolicy(allow_origins=("https://app.example",))
cors_headers = cors.headers_for_origin("https://app.example")
```

## Signing, CSRF, Rate Limits, Audit

```python
from kairos.security import (
    AuditEvent,
    CsrfTokenManager,
    FixedWindowRateLimiter,
    InMemoryAuditSink,
    SecretSigner,
)


signer = SecretSigner("dev-secret")
signed_value = signer.sign("value")

csrf = CsrfTokenManager("csrf-secret")
token = csrf.generate("session-1")

decision = FixedWindowRateLimiter(limit=100, window_seconds=60).check("user-1")

audit = InMemoryAuditSink()
audit.record(AuditEvent(action="login", actor_id="user-1", resource="session"))
```

## Distributed Rate Limits

Use `RedisRateLimitStore` when multiple worker processes or hosts need one shared
rate-limit bucket.

```python
from kairos import Module, provide
from kairos.security import FixedWindowRateLimiter, RedisRateLimitStore


redis_store = RedisRateLimitStore(redis_client)


@Module(
    providers=[
        provide(
            FixedWindowRateLimiter,
            use_value=FixedWindowRateLimiter(
                limit=100,
                window_seconds=60,
                store=redis_store,
            ),
        )
    ],
)
class AppModule:
    pass
```

## HTTP Security Middleware

Declare security controls through `@Module(...)` so they are compiled into the
same request pipeline as application middleware.

```python
from kairos import Module, provide
from kairos.http import Controller, Get
from kairos.security import (
    CorsMiddleware,
    CorsPolicy,
    FixedWindowRateLimiter,
    RateLimitMiddleware,
    SecurityHeadersMiddleware,
    SecurityHeadersPolicy,
)


@Controller("/health")
class HealthController:
    @Get()
    def check(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(
    providers=[
        SecurityHeadersPolicy,
        provide(CorsPolicy, use_value=CorsPolicy(allow_origins=("https://app.example",))),
        provide(
            FixedWindowRateLimiter,
            use_value=FixedWindowRateLimiter(limit=100, window_seconds=60),
        ),
    ],
    middlewares=[
        SecurityHeadersMiddleware,
        CorsMiddleware,
        RateLimitMiddleware,
    ],
    controllers=[HealthController],
)
class AppModule:
    pass
```

## API Key And Permission Guards

```python
from kairos import Module, provide
from kairos.auth import ApiKey, ApiKeyAuthenticator, ApiKeyGuard, Principal, require_permissions
from kairos.http import Controller, Get


principal = Principal(id="service-account", permissions=("orders:read",))


@Controller("/orders")
class OrdersController:
    @Get()
    def list_orders(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(
    providers=[
        provide(
            ApiKeyAuthenticator,
            use_value=ApiKeyAuthenticator((ApiKey("dev-key", principal),)),
        )
    ],
    guards=[
        ApiKeyGuard,
        require_permissions("orders:read"),
    ],
    controllers=[OrdersController],
)
class AppModule:
    pass
```

## Public API

- `Principal`
- `ANONYMOUS_PRINCIPAL`
- `ApiKey`
- `ApiKeyAuthenticationError`
- `ApiKeyAuthenticator`
- `ApiKeyGuard`
- `AuthenticationRequiredError`
- `get_request_principal`
- `JwtHeader`
- `JwtClaims`
- `JwtVerificationError`
- `decode_unverified_jwt`
- `decode_unverified_jwt_header`
- `verify_hs256_jwt`
- `OAuth2Token`
- `extract_bearer_token`
- `OpenIdConfiguration`
- `fetch_openid_configuration`
- `AuthorizationError`
- `PermissionDeniedError`
- `PermissionGuard`
- `has_permission`
- `require_permission`
- `require_permissions`
- `SecurityHeadersPolicy`
- `SecurityHeadersMiddleware`
- `CorsPolicy`
- `CorsMiddleware`
- `CsrfTokenManager`
- `SecretSigner`
- `FixedWindowRateLimiter`
- `InMemoryRateLimitStore`
- `RateLimitDecision`
- `RateLimitMiddleware`
- `RateLimitKeyFunc`
- `RateLimitStore`
- `RedisRateLimitClient`
- `RedisRateLimitStore`
- `AuditEvent`
- `InMemoryAuditSink`
