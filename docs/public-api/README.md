# Public API Reference

Public API version: `0.1.0`.

The public API is exported from `kairos` and `kairos.*` packages. Public classes and
functions use versioned docstrings, and the examples below use only implemented APIs.

## Start Here

```python
from kairos import Module, bootstrap_application, describe_application


@Module()
class AppModule:
    pass


app = bootstrap_application(AppModule)
diagnostics = describe_application(app)

print(diagnostics.as_dict())
```

## API Guides

- [Core, modules, and DI](core.md)
- [HTTP](http.md)
- [Configuration](configuration.md)
- [Testing](testing.md)
- [Observability](observability.md)
- [Data](data.md)
- [Auth and security](auth-security.md)
- [Events, scheduler, and cache](events-scheduler-cache.md)
- [Plugins and AI](plugins-ai.md)
- [CLI](cli.md)

## Public API Rules

- Import user-facing APIs from `kairos` or `kairos.<subsystem>`.
- Prefer decorators and provider declarations over framework internals.
- Treat `src/kairos/internal` as a supported low-level utility package, not a replacement for subsystem APIs.
- Do not import from private implementation files unless the docs explicitly list that import path.

## Package Entry Points

| Package | Purpose |
|---|---|
| `kairos` | Core bootstrap, modules, DI, config primitives |
| `kairos.http` | Controllers, routing, responses, guards, filters, middleware, interceptors |
| `kairos.config` | Config loading, profiles, sources, secret redaction |
| `kairos.testing` | Test application and in-process HTTP client |
| `kairos.observability` | Health checks, request IDs, metrics, structured logging |
| `kairos.data` | Repository, unit-of-work, migration, adapter descriptors |
| `kairos.auth` | Principals, API keys, OAuth2/OIDC/JWT helpers, permissions |
| `kairos.security` | Headers, CORS, CSRF, signing, rate limits, audit sink |
| `kairos.events` | In-process event bus and event handler metadata |
| `kairos.scheduler` | Jobs, cron matching, locks, retries |
| `kairos.cache` | Memory cache, cache keys, cache decorator |
| `kairos.plugins` | Plugin manifests, discovery, extension registry, lifecycle |
| `kairos.ai` | Agent, code generation, documentation, MCP descriptors |
| `kairos.cli` | Command entry point and generator commands |
