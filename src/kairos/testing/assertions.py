from __future__ import annotations

from kairos.testing.http import HTTPTestResponse


def assert_status(response: HTTPTestResponse, status_code: int) -> None:
    """Assert an HTTP response status code.

    Version: 0.1.0.
    """

    if response.status_code != status_code:
        raise AssertionError(f"Expected HTTP status {status_code}, got {response.status_code}.")


def assert_json(response: HTTPTestResponse, expected: object) -> None:
    """Assert an HTTP response JSON body.

    Version: 0.1.0.
    """

    actual = response.json()
    if actual != expected:
        raise AssertionError(f"Expected JSON body {expected!r}, got {actual!r}.")
