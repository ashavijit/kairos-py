from __future__ import annotations

from dataclasses import dataclass

from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response


@dataclass(frozen=True, slots=True)
class SecurityHeadersPolicy:
    """HTTP security headers policy.

    Version: 0.1.0.
    """

    content_security_policy: str | None = "default-src 'self'"
    frame_options: str = "DENY"
    content_type_options: str = "nosniff"
    referrer_policy: str = "no-referrer"

    def headers(self) -> dict[str, str]:
        """Return security headers.

        Version: 0.1.0.
        """

        values = {
            "x-frame-options": self.frame_options,
            "x-content-type-options": self.content_type_options,
            "referrer-policy": self.referrer_policy,
        }
        if self.content_security_policy is not None:
            values["content-security-policy"] = self.content_security_policy
        return values


class SecurityHeadersMiddleware:
    """HTTP middleware that appends security headers.

    Example:
        ```python
        from kairos import Module
        from kairos.security import SecurityHeadersMiddleware, SecurityHeadersPolicy

        @Module(
            providers=[SecurityHeadersPolicy],
            middlewares=[SecurityHeadersMiddleware],
        )
        class AppModule:
            pass
        ```

    Version: 0.1.0.
    """

    def __init__(self, policy: SecurityHeadersPolicy) -> None:
        """Create a security headers middleware.

        Version: 0.1.0.
        """

        self._policy = policy

    async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
        """Append configured security headers to the response.

        Version: 0.1.0.
        """

        response = await call_next(request)
        return _append_headers(response, self._policy.headers())


def _append_headers(response: Response, headers: dict[str, str]) -> Response:
    updated = response
    for name, value in headers.items():
        updated = updated.with_header(name, value)
    return updated
