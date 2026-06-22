from __future__ import annotations


def get_metadata(target: object, name: str, default: object = None) -> object:
    direct = getattr(target, name, None)
    if direct is not None:
        return direct
    function = getattr(target, "__func__", None)
    if function is not None:
        return getattr(function, name, default)
    return default


def set_metadata(target: object, name: str, value: object) -> None:
    if isinstance(target, type):
        type.__setattr__(target, name, value)
        return
    object.__setattr__(target, name, value)
