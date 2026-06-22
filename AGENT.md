# Agent Instructions for Kairos Python Development

These instructions guide coding agents working in this repository. Follow `BASE.md` for the master blueprint and `plan.md` for implementation sequencing.

## 1. Mission

Build Kairos as a high-quality enterprise Python framework. The code should be explicit, typed, testable, and ergonomic for application developers.

The framework must optimize for:

- Clear public APIs.
- Deterministic runtime behavior.
- Fast failure during bootstrap.
- 100K HTTP requests/second in tuned production deployments for simple routes.
- Strong error messages.
- Maintainable internals.
- Excellent testability.

## 2. Before Coding

Before implementing a feature:

1. Read the relevant section of `BASE.md`.
2. Read the relevant phase in `plan.md`.
3. Check whether the change affects public APIs, subsystem boundaries, runtime model, packaging, performance, or compatibility.
4. If it does, create or update an ADR before coding.
5. Look for existing code patterns and follow them.
6. Keep the change scoped to the feature or fix.

Do not introduce broad abstractions, new dependencies, or public APIs just because they might be useful later.

## 3. Do / Don't Rules

Use these rules as the default engineering boundary for all Kairos work.

### Do

- Do read `BASE.md`, `plan.md`, and relevant ADRs before changing framework behavior.
- Do keep the source layout aligned with the final structure in `plan.md`.
- Do implement the smallest coherent slice that advances the current phase.
- Do design public APIs from the user experience first, then implement internals behind them.
- Do make bootstrap, module loading, and DI failures deterministic and easy to diagnose.
- Do write tests with every meaningful behavior change.
- Do mirror source packages in `tests/unit` and broader workflows in `tests/integration`.
- Do add contract tests for public imports, decorators, lifecycle hooks, and extension points.
- Do use precise type hints and validate them with the configured type checker.
- Do keep framework-specific errors actionable.
- Do document new public behavior in docs or examples when the API is stable enough.
- Do prefer optional extras for subsystem integrations such as SQLAlchemy, Redis, Kafka, and OpenTelemetry.
- Do isolate subsystem dependencies so `kairos.core`, `kairos.modules`, and `kairos.di` remain lightweight.
- Do use ADRs for irreversible or expensive-to-reverse decisions.
- Do keep examples runnable and generated app templates tested.
- Do benchmark every request-path abstraction before treating it as stable.
- Do keep reflection, signature inspection, and route compilation out of per-request execution.

### Don't

- Don't add implementation code that contradicts an accepted ADR.
- Don't put HTTP, database, CLI, plugin, or observability assumptions into the DI container.
- Don't make optional integrations required by core framework startup.
- Don't introduce import-time side effects beyond intentional metadata registration.
- Don't hide important behavior behind naming conventions when explicit decorators or providers are clearer.
- Don't add global mutable state without reset hooks and a clear lifecycle owner.
- Don't catch broad exceptions at user-facing boundaries without wrapping them in a Kairos error.
- Don't expose internal modules through public `__init__.py` exports.
- Don't add dependencies to core for convenience when a standard-library solution is enough.
- Don't document aspirational features as implemented features.
- Don't skip tests for errors, edge cases, duplicate registrations, cycles, or invalid module graphs.
- Don't mix generated fixtures, examples, benchmarks, and framework source in the same package.
- Don't silently accept ambiguous provider resolution.
- Don't optimize with caching until invalidation and test isolation are designed.
- Don't reformat unrelated files or perform broad refactors during feature work.
- Don't add middleware, DI, logging, or serialization work to the hot path unless it is measured.
- Don't claim the 100K req/s target is met without reproducible benchmarks and environment details.

## 4. Python Standards

Default to modern Python:

- Target Python 3.12+ unless an accepted ADR says otherwise.
- Use `src/` layout.
- Use `pyproject.toml` as the source of project configuration.
- Use package-relative imports inside `kairos`.
- Include `py.typed` so type information is available to users.
- Prefer dataclasses, protocols, enums, and typed dictionaries where they clarify contracts.
- Use `pathlib.Path` instead of string path manipulation.
- Use `collections.abc` types for input contracts where possible.
- Use `typing.Self`, `typing.Protocol`, `typing.TypeAlias`, and precise generics when they improve API clarity.

Avoid:

- Hidden global mutable state.
- Import-time side effects beyond metadata declarations.
- Catch-all exceptions without re-raising or wrapping with context.
- Dynamic monkeypatching in framework internals.
- Stringly typed contracts when enums, protocols, or value objects would be clearer.
- Overly clever metaclass behavior unless an ADR accepts it.

## 5. Public API Rules

Public APIs include anything imported from:

- `kairos`
- `kairos.core`
- `kairos.di`
- `kairos.modules`
- `kairos.config`
- `kairos.http`
- `kairos.cli`
- `kairos.testing`

For public APIs:

- Keep names stable, short, and predictable.
- Add docstrings with purpose, parameters, return value, and failure modes where useful.
- Export intentionally from `__init__.py`.
- Add tests that import through the public path, not only internal modules.
- Avoid leaking internal implementation classes.
- Prefer explicit decorators and builders over implicit naming conventions.

## 6. Internal API Rules

Internal implementation should live under clearly named internal modules, for example:

- `kairos.core._metadata`
- `kairos.di._container`
- `kairos.modules._graph`

Internal code should still be typed, tested, and readable. Internal does not mean low quality.

## 7. Dependency Injection Rules

DI behavior must be deterministic and inspectable.

Requirements:

- Missing providers fail at bootstrap or first deterministic resolution point.
- Circular dependencies produce framework-specific errors with the dependency path.
- Provider scopes must be explicit.
- Request scope must not leak across requests.
- Test overrides must be first-class and resettable.
- Diagnostics should explain which provider satisfied each token.

Do not rely on function parameter names alone when a stronger token or annotation is available.

## 8. Module System Rules

Module behavior must be predictable.

Requirements:

- Module imports form a validated graph.
- Exported providers are explicit.
- Duplicate providers are detected or resolved by a documented rule.
- Lifecycle hooks run in deterministic order.
- Global modules, lazy modules, and dynamic modules require ADR-backed design before implementation.

## 9. Async and Runtime Rules

Assume async-first runtime until an ADR changes it.

Requirements:

- Use `async def` for framework lifecycle operations that may perform I/O.
- Do not block the event loop with synchronous I/O in async code.
- Keep cancellation behavior in mind for startup, shutdown, requests, and background tasks.
- Wrap framework errors with useful context.
- Keep ASGI boundaries explicit.

## 10. Error Design

Kairos errors should help developers fix problems quickly.

Each framework error should include:

- What failed.
- Where it failed.
- Why it failed when knowable.
- How to fix it.

Prefer framework-specific exception types over raw `ValueError`, `TypeError`, or `RuntimeError` at user-facing boundaries.

## 11. Testing Rules

Every meaningful change needs tests.

Expected test coverage:

- Unit tests for pure logic.
- Integration tests for bootstrapping, DI, module graph, CLI, and HTTP flows.
- Public API tests for exported decorators and helpers.
- Regression tests for bug fixes.

Test style:

- Use `pytest`.
- Prefer small, focused tests.
- Test behavior, not implementation details, unless the implementation detail is itself an internal contract.
- Keep fixtures explicit and local unless shared setup is genuinely repeated.
- Ensure global registries and overrides are reset between tests.

## 12. Tooling Expectations

Use these commands once tooling exists:

```bash
python -m pytest
ruff check .
ruff format --check .
pyright
```

If the repository chooses `mypy` instead of `pyright`, use the accepted project command.

Do not mark work complete until relevant tests and checks pass, or clearly document why they could not be run.

## 13. Documentation Rules

When adding or changing user-facing behavior:

- Update public API docs or design notes.
- Add an ADR for significant decisions.
- Add examples for common workflows once the API is stable.
- Keep docs aligned with tested behavior.

Do not document aspirational behavior as implemented behavior.

## 14. Dependency Rules

Add dependencies conservatively.

Before adding a dependency:

- Confirm it solves a real current problem.
- Check maintenance health, license, type support, and transitive dependency weight.
- Prefer optional extras for subsystem integrations.
- Record the decision in an ADR if it affects architecture or public APIs.

Framework core should stay small.

## 15. Commit Hygiene

Keep changes reviewable:

- Separate design, implementation, tests, and generated changes when practical.
- Do not reformat unrelated files.
- Do not move code without a clear reason.
- Do not delete user work unless explicitly asked.
- Include tests with behavior changes.

## 16. Implementation Order

Follow this order unless the user explicitly redirects:

1. Phase 0 ADRs and tooling.
2. Package scaffold.
3. Bootstrap skeleton.
4. Metadata registry.
5. Module graph.
6. DI container.
7. Config.
8. CLI.
9. HTTP layer.
10. Testing utilities.
11. Data and platform adapters.
12. Plugin system.
13. Public API stabilization.

## 17. Definition of Done

A coding task is done when:

- The requested behavior is implemented.
- Tests cover the behavior.
- Public APIs are documented.
- Significant decisions have ADRs.
- Formatting, linting, typing, and tests pass where available.
- The final response names the changed files and any checks run.
