from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import cast
from urllib.parse import parse_qs

from kairos.http.types import ASGIMessage, ASGIReceive, ASGIScope


@dataclass(slots=True)
class Request:
    """HTTP request wrapper for Kairos handlers.

    Version: 0.1.0.
    """

    scope: ASGIScope
    receive: ASGIReceive
    path_params: dict[str, str] = field(default_factory=lambda: {})
    _body: bytes | None = None

    @property
    def method(self) -> str:
        """Return the HTTP request method.

        Version: 0.1.0.
        """

        return str(self.scope.get("method", "GET")).upper()

    @property
    def path(self) -> str:
        """Return the HTTP request path.

        Version: 0.1.0.
        """

        return str(self.scope.get("path", "/"))

    @property
    def headers(self) -> dict[str, str]:
        """Return request headers as lowercase string keys.

        Version: 0.1.0.
        """

        raw_headers = self.scope.get("headers", ())
        if not isinstance(raw_headers, tuple | list):
            return {}
        header_pairs = cast(Sequence[tuple[bytes, bytes]], raw_headers)
        return {
            name.decode("latin-1").lower(): value.decode("latin-1") for name, value in header_pairs
        }

    @property
    def query_params(self) -> dict[str, str]:
        """Return query parameters.

        Version: 0.1.0.
        """

        raw_query = self.scope.get("query_string", b"")
        if isinstance(raw_query, str):
            query_string = raw_query
        elif isinstance(raw_query, bytes):
            query_string = raw_query.decode()
        else:
            query_string = ""
        parsed = parse_qs(query_string, keep_blank_values=True)
        return {key: values[-1] for key, values in parsed.items()}

    async def body(self) -> bytes:
        """Read and cache the request body.

        Version: 0.1.0.
        """

        if self._body is not None:
            return self._body
        chunks: list[bytes] = []
        while True:
            message = await self.receive()
            chunks.append(_message_body(message))
            if not message.get("more_body", False):
                break
        self._body = b"".join(chunks)
        return self._body

    async def json(self) -> object:
        """Read and parse the request body as JSON.

        Version: 0.1.0.
        """

        return json.loads((await self.body()).decode())


def _message_body(message: ASGIMessage) -> bytes:
    body = message.get("body", b"")
    if isinstance(body, bytes):
        return body
    if isinstance(body, str):
        return body.encode()
    return b""
