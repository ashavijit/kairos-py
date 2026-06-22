from __future__ import annotations

from collections.abc import Callable
from uuid import uuid4

from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response

REQUEST_ID_HEADER = "x-request-id"
REQUEST_ID_SCOPE_KEY = "kairos.request_id"
RequestIdGenerator = Callable[[], str]


class RequestIdInterceptor:
    """HTTP interceptor that propagates a request id.

    Version: 0.1.0.
    """

    def __init__(
        self,
        header_name: str = REQUEST_ID_HEADER,
        generator: RequestIdGenerator | None = None,
    ) -> None:
        """Create a request id interceptor.

        Version: 0.1.0.
        """

        self._header_name = header_name.lower()
        self._generator = generator or _default_request_id

    async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
        """Propagate a request id around the next handler.

        Version: 0.1.0.
        """

        request_id = get_request_id(request, header_name=self._header_name)
        if request_id is None:
            request_id = self._generator()
        request.scope[REQUEST_ID_SCOPE_KEY] = request_id
        response = await call_next(request)
        return response.with_header(self._header_name, request_id)


def get_request_id(
    request: Request,
    *,
    header_name: str = REQUEST_ID_HEADER,
) -> str | None:
    """Return the current request id when available.

    Version: 0.1.0.
    """

    value = request.scope.get(REQUEST_ID_SCOPE_KEY)
    if isinstance(value, str) and value:
        return value
    header_value = request.headers.get(header_name.lower())
    return header_value or None


def _default_request_id() -> str:
    return uuid4().hex
