# Kairos

Kairos is an enterprise application framework for Python.

Current package API version: `0.1.0`.

## Documentation

- [Public API reference](docs/public-api/README.md)
- [Release process](docs/release-process.md)

## Development

Use `uv` for local development.

```bash
uv sync --all-extras --dev
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run python benchmarks/performance_gates.py
uv build
```
