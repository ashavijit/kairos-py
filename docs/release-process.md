# Release Process

Public API version: `0.1.0`.

Kairos releases must be reproducible, tested, and performance-gated before publishing.

## Versioning

Kairos follows semantic versioning.

- Increment `MAJOR` for documented public API removals or incompatible behavior.
- Increment `MINOR` for backward-compatible public APIs, adapters, or framework capabilities.
- Increment `PATCH` for bug fixes, docs, packaging, CI, and internal changes.

The release version must match in:

- `pyproject.toml`
- `src/kairos/__init__.py`
- `CHANGELOG.md`
- public API docs that declare the current API version

## Required Checks

Run these checks before tagging a release:

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run python benchmarks/performance_gates.py
uv build
```

## Tagging

Use annotated version tags:

```bash
git tag -a v0.1.0 -m "Release v0.1.0"
git push origin v0.1.0
```

The release workflow builds the package and publishes to PyPI only for `v*` tags when
`PYPI_API_TOKEN` is configured.
