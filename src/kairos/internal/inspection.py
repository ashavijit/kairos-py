from __future__ import annotations

import inspect


def callable_name(value: object) -> str:
    """Return a human-readable callable name.

    Version: 0.1.0.
    """

    return str(getattr(value, "__qualname__", getattr(value, "__name__", repr(value))))


def required_parameters(callable_value: object) -> tuple[str, ...]:
    """Return required parameter names for a callable.

    Version: 0.1.0.
    """

    if not callable(callable_value):
        raise TypeError(f"{callable_value!r} is not callable.")
    signature = inspect.signature(callable_value)
    return tuple(
        parameter.name
        for parameter in signature.parameters.values()
        if parameter.default is inspect.Parameter.empty
        and parameter.kind
        in {
            inspect.Parameter.POSITIONAL_ONLY,
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
            inspect.Parameter.KEYWORD_ONLY,
        }
    )
