from __future__ import annotations


def ensure_instance[T](value: object, expected_type: type[T]) -> T:
    """Return a typed value after runtime instance validation.

    Version: 0.1.0.
    """

    if not isinstance(value, expected_type):
        raise TypeError(f"Expected {expected_type.__name__}, got {type(value).__name__}.")
    return value
