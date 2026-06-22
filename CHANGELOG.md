# Changelog

All notable changes to Kairos are tracked here.

Kairos uses semantic versioning:

- `MAJOR` changes break documented public APIs.
- `MINOR` changes add public APIs or behavior in a backward-compatible way.
- `PATCH` changes fix bugs, docs, packaging, or internal behavior without changing public APIs.

## 0.1.0 - Unreleased

### Added

- Core application bootstrap, module graph, and dependency injection container.
- ASGI HTTP runtime with radix-tree routing.
- Controllers, request/response helpers, middleware, guards, filters, and interceptors.
- Configuration, observability, testing, auth, security, data, events, scheduler, cache, plugins, AI, and CLI package surfaces.
- Public API documentation with versioned examples.
- Performance gates for router, ASGI, middleware, DI resolution, and cold-start regressions.
- Release workflows and PyPI package metadata.
