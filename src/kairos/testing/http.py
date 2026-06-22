from __future__ import annotations

import asyncio
import json
from collections.abc import Sequence
from dataclasses import dataclass
from typing import cast

from kairos.http import KairosASGIApp
from kairos.http.types import ASGIMessage


@dataclass(frozen=True, slots=True)
class HTTPTestResponse:
    """HTTP response captured by the in-process test client.

    Version: 0.1.0.
    """

    status_code: int
    headers: tuple[tuple[bytes, bytes], ...]
    body: bytes

    def text(self) -> str:
        """Decode the response body as text.

        Version: 0.1.0.
        """

        return self.body.decode()

    def json(self) -> object:
        """Decode the response body as JSON.

        Version: 0.1.0.
        """

        return json.loads(self.body.decode())

    def header(self, name: str) -> str | None:
        """Return a response header by lowercase-insensitive name.

        Version: 0.1.0.
        """

        expected = name.lower().encode()
        for key, value in self.headers:
            if key.lower() == expected:
                return value.decode()
        return None


class HTTPTestClient:
    """In-process ASGI HTTP test client.

    Version: 0.1.0.
    """

    def __init__(self, app: KairosASGIApp) -> None:
        """Create a test client for an ASGI app.

        Version: 0.1.0.
        """

        self._app = app

    def get(
        self,
        path: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> HTTPTestResponse:
        """Send an in-process GET request.

        Version: 0.1.0.
        """

        return self.request("GET", path, headers=headers)

    def request(
        self,
        method: str,
        path: str,
        *,
        headers: dict[str, str] | None = None,
        body: bytes = b"",
    ) -> HTTPTestResponse:
        """Send an in-process HTTP request.

        Version: 0.1.0.
        """

        return asyncio.run(
            self.request_async(method, path, headers=headers, body=body),
        )

    async def request_async(
        self,
        method: str,
        path: str,
        *,
        headers: dict[str, str] | None = None,
        body: bytes = b"",
    ) -> HTTPTestResponse:
        """Send an in-process HTTP request asynchronously.

        Version: 0.1.0.
        """

        messages: list[ASGIMessage] = []
        received = False

        async def receive() -> ASGIMessage:
            nonlocal received
            if received:
                return {"type": "http.request", "body": b"", "more_body": False}
            received = True
            return {"type": "http.request", "body": body, "more_body": False}

        async def send(message: ASGIMessage) -> None:
            messages.append(message)

        await self._app(
            {
                "type": "http",
                "method": method,
                "path": path,
                "headers": _encode_headers(headers or {}),
            },
            receive,
            send,
        )
        return _response_from_messages(messages)


def _encode_headers(headers: dict[str, str]) -> list[tuple[bytes, bytes]]:
    return [(key.lower().encode(), value.encode()) for key, value in headers.items()]


def _response_from_messages(messages: list[ASGIMessage]) -> HTTPTestResponse:
    start = next(message for message in messages if message.get("type") == "http.response.start")
    body_parts = [
        message.get("body", b"")
        for message in messages
        if message.get("type") == "http.response.body"
    ]
    raw_headers = start.get("headers", ())
    raw_status = start.get("status", 500)
    return HTTPTestResponse(
        status_code=raw_status if isinstance(raw_status, int) else 500,
        headers=_normalize_headers(raw_headers),
        body=b"".join(
            part if isinstance(part, bytes) else str(part).encode() for part in body_parts
        ),
    )


def _normalize_headers(raw_headers: object) -> tuple[tuple[bytes, bytes], ...]:
    if not isinstance(raw_headers, tuple | list):
        return ()
    headers: list[tuple[bytes, bytes]] = []
    for item in cast(Sequence[object], raw_headers):
        if not isinstance(item, tuple):
            continue
        header = cast(tuple[object, ...], item)
        if len(header) != 2:
            continue
        key = header[0]
        value = header[1]
        if isinstance(key, bytes) and isinstance(value, bytes):
            headers.append((key, value))
    return tuple(headers)
