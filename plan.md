# Kairos Python Framework Development Plan

> Status: Pre-implementation
> Source: BASE.md
> Goal: Build Kairos as an enterprise Python backend framework with strong architecture, dependency injection, module composition, and first-class developer experience.

## 1. Operating Principles

Kairos should feel like the Python equivalent of Spring Boot: opinionated enough to remove boilerplate, explicit enough to stay debuggable, and modular enough for enterprise systems.

Core principles:

- Prefer boring, proven Python primitives over hidden magic.
- Treat public APIs as product surface. Every decorator, base class, lifecycle hook, and CLI command must be documented and tested.
- Keep runtime reflection controlled and cached. Startup cost matters.
- Make dependency injection deterministic, inspectable, and fail-fast.
- Make async behavior the default unless an accepted ADR says otherwise.
- Design every request-path feature against a target of 100K HTTP requests/second in tuned production deployments.
- Require ADRs for decisions that affect public APIs, subsystem boundaries, performance, runtime model, packaging, or compatibility.

## 2. Initial Technical Assumptions

These assumptions unblock planning. They must be confirmed or changed through ADRs before implementation hardens around them.

| Area | Working Assumption | Required ADR |
|------|--------------------|--------------|
| Python version | Python 3.12+ | ADR-001 |
| Runtime model | asyncio-first ASGI runtime | ADR-002 |
| DI container | Build a small Kairos-native container | ADR-003 |
| HTTP layer | Adapter-first design over Starlette-compatible ASGI | ADR-004 |
| ORM layer | Opinionated adapter over SQLAlchemy 2.0 first | ADR-005 |
| CLI | Typer-based CLI | ADR-006 |
| License | Apache 2.0 unless project leadership decides otherwise | ADR-007 |
| Distribution | Open source core with optional enterprise extension points | ADR-008 |
| Performance target | 100K HTTP requests/second for simple routes in tuned multi-worker deployments | ADR-009 |

## 3. Final Repository Structure

This is the target repository layout for Kairos v1.0. Early milestones should create only the directories needed for the current phase, but all implementation work should converge on this structure.

```text
kairos-py/
|-- .github/
|   |-- ISSUE_TEMPLATE/
|   |   |-- bug_report.md
|   |   |-- feature_request.md
|   |   `-- rfc.md
|   |-- pull_request_template.md
|   `-- workflows/
|       |-- ci.yml
|       |-- release.yml
|       `-- docs.yml
|-- .vscode/
|   |-- extensions.json
|   `-- settings.json
|-- src/
|   `-- kairos/
|       |-- __init__.py
|       |-- py.typed
|       |-- core/
|       |   |-- __init__.py
|       |   |-- application.py
|       |   |-- bootstrap.py
|       |   |-- diagnostics.py
|       |   |-- errors.py
|       |   |-- lifecycle.py
|       |   |-- runtime.py
|       |   `-- _metadata.py
|       |-- modules/
|       |   |-- __init__.py
|       |   |-- decorators.py
|       |   |-- definitions.py
|       |   |-- graph.py
|       |   |-- loader.py
|       |   |-- validation.py
|       |   `-- lifecycle.py
|       |-- di/
|       |   |-- __init__.py
|       |   |-- container.py
|       |   |-- errors.py
|       |   |-- providers.py
|       |   |-- scopes.py
|       |   |-- tokens.py
|       |   `-- overrides.py
|       |-- config/
|       |   |-- __init__.py
|       |   |-- loader.py
|       |   |-- profiles.py
|       |   |-- schema.py
|       |   |-- secrets.py
|       |   `-- sources.py
|       |-- http/
|       |   |-- __init__.py
|       |   |-- app.py
|       |   |-- controllers.py
|       |   |-- decorators.py
|       |   |-- exceptions.py
|       |   |-- filters.py
|       |   |-- guards.py
|       |   |-- interceptors.py
|       |   |-- middleware.py
|       |   |-- requests.py
|       |   |-- responses.py
|       |   |-- routing.py
|       |   `-- asgi.py
|       |-- data/
|       |   |-- __init__.py
|       |   |-- repositories.py
|       |   |-- unit_of_work.py
|       |   |-- migrations.py
|       |   `-- adapters/
|       |       |-- __init__.py
|       |       |-- sqlalchemy.py
|       |       |-- postgres.py
|       |       |-- mysql.py
|       |       |-- mongodb.py
|       |       `-- redis.py
|       |-- auth/
|       |   |-- __init__.py
|       |   |-- api_keys.py
|       |   |-- jwt.py
|       |   |-- oauth2.py
|       |   |-- oidc.py
|       |   |-- permissions.py
|       |   `-- principals.py
|       |-- security/
|       |   |-- __init__.py
|       |   |-- audit.py
|       |   |-- cors.py
|       |   |-- csrf.py
|       |   |-- encryption.py
|       |   |-- headers.py
|       |   `-- rate_limits.py
|       |-- observability/
|       |   |-- __init__.py
|       |   |-- health.py
|       |   |-- logging.py
|       |   |-- metrics.py
|       |   `-- tracing.py
|       |-- events/
|       |   |-- __init__.py
|       |   |-- bus.py
|       |   |-- decorators.py
|       |   |-- handlers.py
|       |   `-- adapters/
|       |       |-- __init__.py
|       |       |-- kafka.py
|       |       |-- nats.py
|       |       `-- rabbitmq.py
|       |-- scheduler/
|       |   |-- __init__.py
|       |   |-- cron.py
|       |   |-- jobs.py
|       |   |-- locks.py
|       |   `-- retries.py
|       |-- cache/
|       |   |-- __init__.py
|       |   |-- decorators.py
|       |   |-- keys.py
|       |   |-- policies.py
|       |   `-- stores.py
|       |-- plugins/
|       |   |-- __init__.py
|       |   |-- discovery.py
|       |   |-- extension_points.py
|       |   |-- lifecycle.py
|       |   |-- manifest.py
|       |   `-- registry.py
|       |-- cli/
|       |   |-- __init__.py
|       |   |-- app.py
|       |   |-- commands/
|       |   |   |-- __init__.py
|       |   |   |-- doctor.py
|       |   |   |-- generate.py
|       |   |   |-- new.py
|       |   |   `-- run.py
|       |   `-- templates/
|       |       |-- app/
|       |       |-- module/
|       |       |-- provider/
|       |       `-- controller/
|       |-- testing/
|       |   |-- __init__.py
|       |   |-- application.py
|       |   |-- assertions.py
|       |   |-- fixtures.py
|       |   |-- http.py
|       |   `-- overrides.py
|       |-- ai/
|       |   |-- __init__.py
|       |   |-- agents.py
|       |   |-- codegen.py
|       |   |-- docs.py
|       |   `-- mcp.py
|       `-- internal/
|           |-- __init__.py
|           |-- compatibility.py
|           |-- imports.py
|           |-- inspection.py
|           `-- typing.py
|-- tests/
|   |-- conftest.py
|   |-- unit/
|   |   |-- core/
|   |   |-- modules/
|   |   |-- di/
|   |   |-- config/
|   |   |-- http/
|   |   |-- cli/
|   |   `-- testing/
|   |-- integration/
|   |   |-- bootstrap/
|   |   |-- cli/
|   |   |-- http/
|   |   |-- data/
|   |   `-- plugins/
|   |-- contract/
|   |   |-- public_api/
|   |   `-- extension_points/
|   |-- e2e/
|   |   |-- hello_world/
|   |   `-- generated_apps/
|   `-- performance/
|       |-- cold_start/
|       `-- di_resolution/
|-- docs/
|   |-- adr/
|   |   |-- ADR-001-python-version-target.md
|   |   |-- ADR-002-async-runtime-model.md
|   |   `-- README.md
|   |-- design/
|   |   |-- 01-vision.md
|   |   |-- 02-architecture.md
|   |   |-- 03-project-structure.md
|   |   |-- 04-module-system.md
|   |   |-- 05-dependency-injection.md
|   |   |-- 06-http-layer.md
|   |   |-- 07-orm-layer.md
|   |   |-- 08-cli.md
|   |   |-- 09-configuration.md
|   |   |-- 10-plugin-system.md
|   |   |-- 11-authentication.md
|   |   |-- 12-observability.md
|   |   |-- 13-event-system.md
|   |   |-- 14-scheduler.md
|   |   |-- 15-cache.md
|   |   |-- 16-security.md
|   |   |-- 17-testing.md
|   |   |-- 18-ai-features.md
|   |   |-- 19-performance.md
|   |   |-- 20-deployment.md
|   |   |-- 21-developer-experience.md
|   |   |-- 22-public-apis.md
|   |   |-- 23-internal-apis.md
|   |   |-- 24-roadmap.md
|   |   `-- 25-governance.md
|   `-- public-api/
|       |-- decorators.md
|       |-- lifecycle.md
|       |-- modules.md
|       |-- dependency-injection.md
|       |-- configuration.md
|       |-- http.md
|       |-- testing.md
|       `-- plugins.md
|-- tutorials/
|   |-- 01-hello-world.md
|   |-- 02-configuration.md
|   |-- 03-dependency-injection.md
|   |-- 04-http-controller.md
|   |-- 05-testing.md
|   `-- 06-plugin.md
|-- examples/
|   `-- hello-world/
|       |-- pyproject.toml
|       |-- README.md
|       `-- src/
|           `-- hello_world/
|               |-- __init__.py
|               |-- app.py
|               `-- main.py
|-- benchmarks/
|   |-- cold_start.py
|   |-- di_resolution.py
|   `-- http_routing.py
|-- scripts/
|   |-- check.sh
|   |-- format.sh
|   |-- release.sh
|   `-- update_docs.sh
|-- rfc/
|   `-- README.md
|-- changelog.d/
|   `-- README.md
|-- .editorconfig
|-- .gitignore
|-- AGENT.md
|-- BASE.md
|-- CHANGELOG.md
|-- CONTRIBUTING.md
|-- LICENSE
|-- README.md
|-- SECURITY.md
|-- pyproject.toml
|-- plan.md
`-- uv.lock
```

Structure rules:

- `src/kairos/core` owns application bootstrap, lifecycle, diagnostics, runtime errors, and metadata primitives.
- `src/kairos/modules` owns module decorators, module definitions, graph building, loading, and validation.
- `src/kairos/di` owns dependency resolution only. It should not know about HTTP, data, CLI, or plugins except through explicit extension points.
- `src/kairos/http` owns web-facing abstractions and ASGI adaptation. It should depend on core, modules, DI, and config, not the other way around.
- `src/kairos/data`, `auth`, `security`, `observability`, `events`, `scheduler`, and `cache` are optional subsystem packages. Core startup must not require them.
- `src/kairos/plugins` owns plugin discovery and lifecycle. Plugin-specific integrations should live in plugins, not in core.
- `src/kairos/internal` is shared implementation support. Nothing from this package should be documented as public API.
- Tests mirror the source layout. Public API behavior belongs in `tests/contract/public_api`.
- Docs distinguish design decisions, public API reference, and tutorials. Do not mix speculative design with implemented behavior.

## 4. Development Phases

### Phase 0 - Foundation Decisions

Purpose: convert the blueprint blockers into accepted technical direction.

Deliverables:

- Create `docs/adr/ADR-001-python-version-target.md`.
- Create `docs/adr/ADR-002-async-runtime-model.md`.
- Create `docs/adr/ADR-003-di-container-strategy.md`.
- Create `docs/adr/ADR-004-http-foundation.md`.
- Create `docs/adr/ADR-005-data-layer-foundation.md`.
- Create `docs/adr/ADR-006-cli-framework.md`.
- Create initial `pyproject.toml`.
- Set package layout under `src/kairos`.
- Set test layout under `tests`.
- Configure linting, formatting, typing, and tests.

Exit criteria:

- ADRs for all implementation blockers are accepted.
- `python -m pytest` runs.
- `ruff check`, `ruff format --check`, and static typing checks run in CI or local scripts.

### Phase 1 - Kernel, Metadata, and Boot Process

Purpose: create the smallest runtime capable of loading a Kairos application.

Deliverables:

- Application bootstrap API.
- Internal metadata registry.
- Module discovery and module graph construction.
- Lifecycle hooks for startup and shutdown.
- Structured framework errors with actionable messages.
- Basic diagnostic output for resolved modules and providers.

Candidate public API:

```python
from kairos import KairosApplication, Module

@Module(imports=[], providers=[], controllers=[])
class AppModule:
    pass

app = KairosApplication.create(AppModule)
```

Exit criteria:

- A minimal app module can be bootstrapped in tests.
- Invalid module graphs fail before runtime serving begins.
- Startup and shutdown hooks are deterministic and tested.

### Phase 2 - Dependency Injection

Purpose: provide a deterministic, typed, inspectable DI container.

Deliverables:

- Provider registration model.
- Constructor injection.
- Token-based injection.
- Singleton, transient, and request scopes.
- Provider override support for tests.
- Cycle detection with clear error messages.
- Container diagnostics.

Exit criteria:

- DI resolution is deterministic.
- Cycles and missing providers fail with useful errors.
- Tests cover normal resolution, scopes, overrides, cycles, and interface tokens.

### Phase 3 - Configuration

Purpose: make environment and application configuration explicit and validated.

Deliverables:

- Configuration module.
- Environment variable loader.
- Profile support.
- Schema validation strategy.
- Secret value handling.
- Test helpers for isolated configuration.

Exit criteria:

- Apps can load typed configuration during bootstrap.
- Missing or invalid required config fails at startup.
- Secret values are redacted in logs and diagnostics.

### Phase 4 - CLI and Developer Experience

Purpose: give developers a useful entry point for creating and operating Kairos apps.

Deliverables:

- `kai` CLI entry point.
- `kai new`.
- `kai generate module`.
- `kai generate provider`.
- `kai generate controller`.
- `kai run`.
- `kai doctor`.
- Local development reload strategy.

Exit criteria:

- A generated hello-world app boots without manual edits.
- CLI output is concise, structured, and actionable.
- Generator output passes formatting, linting, typing, and tests.

### Phase 5 - HTTP Layer

Purpose: expose the first user-facing application layer.

Deliverables:

- Controller decorator.
- Route decorators.
- Request and response abstractions.
- Middleware pipeline.
- Exception filters.
- Guards.
- Interceptors.
- ASGI adapter.

Candidate public API:

```python
from kairos.http import Controller, Get

@Controller("/health")
class HealthController:
    @Get("/")
    async def check(self) -> dict[str, str]:
        return {"status": "ok"}
```

Exit criteria:

- A generated app can serve HTTP through ASGI.
- Controller discovery works through modules.
- Error handling and middleware ordering are tested.

### Phase 6 - Testing Toolkit

Purpose: make Kairos applications easy to test without custom harnesses.

Deliverables:

- Test application builder.
- Provider override helpers.
- HTTP client fixture.
- Config override helpers.
- Module graph inspection helpers.

Exit criteria:

- Example apps have unit and integration tests using Kairos testing utilities.
- Testing APIs are documented and stable enough for early adopters.

### Phase 7 - Data, Observability, and Platform Integrations

Purpose: add enterprise capabilities after the kernel and HTTP layer are stable.

Deliverables:

- SQLAlchemy-backed repository adapter.
- Unit of Work abstraction.
- Migration integration strategy.
- Structured logging.
- OpenTelemetry hooks.
- Health checks.
- Metrics hooks.
- Cache abstraction.
- Event abstraction.
- Scheduler abstraction.

Exit criteria:

- Each integration is optional and module-scoped.
- No platform integration is required for hello-world startup.
- Integration tests cover adapter boundaries rather than only mocks.

### Phase 8 - Plugin System and Public API Stabilization

Purpose: make Kairos extensible without weakening core guarantees.

Deliverables:

- Plugin lifecycle.
- Plugin metadata.
- Plugin loading and isolation rules.
- Extension point registry.
- Public API reference.
- Compatibility policy.

Exit criteria:

- A plugin can add providers, CLI commands, and framework extensions through documented hooks.
- Public APIs are listed in docs and exported intentionally.
- Internal APIs remain importable only from internal namespaces.

## 5. Quality Bar

Every implementation change should meet this bar:

- Tests cover the changed behavior.
- Public APIs have docstrings and public documentation notes.
- Errors explain what failed, where it failed, and how to fix it.
- Async code is cancellation-aware where relevant.
- Type hints are precise enough for users and maintainers.
- No public API is introduced without a design note or ADR when the decision is significant.
- Framework internals avoid global mutable state except controlled registries with reset hooks for tests.
- Hot request paths avoid reflection, repeated signature inspection, unnecessary allocations, and dependency imports.
- Every request-path abstraction must have a benchmark before it is considered stable.

## 6. Testing Strategy

Test layers:

- Unit tests for pure runtime logic, metadata, DI resolution, and config parsing.
- Integration tests for bootstrapping, module composition, CLI generation, and HTTP serving.
- Contract tests for public decorators and extension points.
- Regression tests for every bug fix.
- Example tests to ensure generated apps remain valid.

Minimum expected tools:

- `pytest` for tests.
- `pytest-asyncio` or AnyIO-based test utilities for async flows.
- `ruff` for linting and formatting.
- `pyright` or `mypy` for static type checks.
- `coverage` for coverage reporting once the core stabilizes.

## 7. Documentation Strategy

Documentation should evolve beside the code.

Required docs:

- ADRs for major decisions.
- Public API reference for decorators, lifecycle hooks, and base classes.
- Internal design notes for boot, module graph, DI, metadata, and HTTP routing.
- Tutorials for hello-world, config, DI, HTTP controller, testing, and deployment.
- Migration notes for breaking changes.

## 8. Milestone Targets

| Milestone | Target Outcome |
|-----------|----------------|
| M0 | ADRs accepted, repo scaffolded, tooling installed |
| M1 | Minimal app boots from an app module |
| M2 | DI container supports providers, scopes, overrides, and diagnostics |
| M3 | Config system and CLI generators work |
| M4 | HTTP hello-world app serves through ASGI |
| M5 | Testing toolkit supports application and HTTP integration tests |
| M6 | Data, observability, cache, events, and scheduler have stable adapter interfaces |
| M7 | Plugin system and public API reference are ready for alpha release |

## 9. Immediate Next Actions

1. Write and accept Phase 0 ADRs.
2. Create `pyproject.toml` with package metadata and tooling.
3. Create `src/kairos` and `tests` directories.
4. Implement only the bootstrap skeleton needed for a failing-then-passing hello-world test.
5. Add the first example app after bootstrap and DI have minimal behavior.

## 10. Non-Goals for the First Implementation Pass

- No full ORM implementation before the core, DI, config, CLI, and HTTP layer are stable.
- No custom web server before the ASGI adapter is proven insufficient.
- No marketplace implementation before plugin lifecycle and extension points exist.
- No AI code generation before public APIs and generators are stable.
- No enterprise edition split before licensing and governance are accepted.
