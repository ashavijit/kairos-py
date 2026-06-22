from __future__ import annotations

from importlib import import_module


def import_string(path: str) -> object:
    """Import an object from 'module:attribute' or 'module.attribute'.

    Version: 0.1.0.
    """

    module_name, separator, attribute_name = path.partition(":")
    if not separator:
        module_name, _, attribute_name = path.rpartition(".")
    if not module_name or not attribute_name:
        raise ImportError(f"Import path {path!r} must include a module and attribute.")
    module = import_module(module_name)
    try:
        return getattr(module, attribute_name)
    except AttributeError as exc:
        raise ImportError(f"Import path {path!r} could not be resolved.") from exc
