from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Response:
    """HTTP response.

    Version: 0.1.0.
    """

    body: bytes = b""
    status_code: int = 200
    headers: tuple[tuple[bytes, bytes], ...] = ()

    @classmethod
    def text(
        cls,
        body: str,
        *,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create a plain text response.

        Version: 0.1.0.
        """

        return cls(
            body=body.encode(),
            status_code=status_code,
            headers=_headers(headers, content_type="text/plain; charset=utf-8"),
        )

    @classmethod
    def json(
        cls,
        body: object,
        *,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create a JSON response.

        Version: 0.1.0.
        """

        return cls(
            body=json.dumps(body, separators=(",", ":")).encode(),
            status_code=status_code,
            headers=_headers(headers, content_type="application/json"),
        )

    @classmethod
    def bytes(
        cls,
        body: bytes,
        *,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
    ) -> Response:
        """Create a bytes response.

        Version: 0.1.0.
        """

        return cls(
            body=body,
            status_code=status_code,
            headers=_headers(headers, content_type="application/octet-stream"),
        )

    def with_header(self, name: str, value: str) -> Response:
        """Return a copy with an appended header.

        Version: 0.1.0.
        """

        return Response(
            body=self.body,
            status_code=self.status_code,
            headers=(*self.headers, (name.lower().encode(), value.encode())),
        )


def response_from_result(result: object) -> Response:
    """Convert a handler result into a response.

    Version: 0.1.0.
    """

    if isinstance(result, Response):
        return result
    if result is None:
        return Response(status_code=204)
    if isinstance(result, bytes):
        return Response.bytes(result)
    if isinstance(result, str):
        return Response.text(result)
    return Response.json(result)


def _headers(
    headers: Mapping[str, str] | None,
    *,
    content_type: str,
) -> tuple[tuple[bytes, bytes], ...]:
    values: list[tuple[bytes, bytes]] = [(b"content-type", content_type.encode())]
    if headers is not None:
        values.extend((key.lower().encode(), value.encode()) for key, value in headers.items())
    return tuple(values)
