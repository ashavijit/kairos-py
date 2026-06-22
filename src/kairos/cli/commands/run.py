from __future__ import annotations

from importlib import import_module


def validate_asgi_import(import_path: str) -> object:
    """Resolve an ASGI import path.

    Version: 0.1.0.
    """

    module_name, separator, attribute_name = import_path.partition(":")
    if not module_name or not separator or not attribute_name:
        raise RuntimeError("ASGI app must be provided as 'module:attribute'.")
    module = import_module(module_name)
    try:
        return getattr(module, attribute_name)
    except AttributeError as exc:
        raise RuntimeError(f"ASGI app attribute {attribute_name!r} was not found.") from exc


def run_asgi_app(
    import_path: str,
    *,
    host: str = "127.0.0.1",
    port: int = 8000,
) -> int:
    """Run an ASGI app with uvicorn when the HTTP extra is installed.

    Version: 0.1.0.
    """

    validate_asgi_import(import_path)
    try:
        uvicorn = import_module("uvicorn")
    except ImportError as exc:
        raise RuntimeError("Install kairos[http] to use 'kai run'.") from exc
    run = getattr(uvicorn, "run", None)
    if not callable(run):
        raise RuntimeError("Installed uvicorn package does not expose run().")
    run(import_path, host=host, port=port)
    return 0
