from __future__ import annotations

from collections.abc import Mapping

SENSITIVE_KEY_MARKERS = ("SECRET", "TOKEN", "PRIVATE_KEY", "API_KEY")


def is_secret_key(key: str) -> bool:
    """Return whether a configuration key should be treated as secret.

    Version: 0.1.0.
    """

    normalized = key.upper()
    return any(marker in normalized for marker in SENSITIVE_KEY_MARKERS) or "PASS" in normalized


def redact_value(key: str, value: str, *, replacement: str = "***") -> str:
    """Redact a value when the key is secret-like.

    Version: 0.1.0.
    """

    return replacement if is_secret_key(key) else value


def redact_mapping(
    values: Mapping[str, str],
    *,
    replacement: str = "***",
) -> dict[str, str]:
    """Return a redacted copy of a configuration mapping.

    Version: 0.1.0.
    """

    return {
        key: redact_value(key, value, replacement=replacement)
        for key, value in sorted(values.items())
    }
