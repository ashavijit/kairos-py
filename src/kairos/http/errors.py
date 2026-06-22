from __future__ import annotations

from collections.abc import Mapping

from kairos.core.errors import KairosError


class HttpError(KairosError):
    """Base class for Kairos HTTP errors.

    Version: 0.1.0.
    """


class InvalidRouteError(HttpError):
    """Raised when an HTTP route or controller declaration is invalid.

    Version: 0.1.0.
    """


class DuplicateRouteError(HttpError):
    """Raised when two handlers register the same method and path.

    Version: 0.1.0.
    """


class HTTPException(HttpError):
    """Exception converted to an HTTP error response.

    Version: 0.1.0.
    """

    def __init__(
        self,
        status_code: int,
        detail: object,
        *,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.headers = dict(headers or {})
