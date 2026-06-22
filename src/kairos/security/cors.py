from __future__ import annotations

from dataclasses import dataclass

from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response


@dataclass(frozen=True, slots=True)
class CorsPolicy:
    """CORS policy.

    Version: 0.1.0.
    """

    allow_origins: tuple[str, ...] = ()
    allow_methods: tuple[str, ...] = ("GET", "POST", "PUT", "PATCH", "DELETE")
    allow_headers: tuple[str, ...] = ("content-type", "authorization")

    def headers_for_origin(self, origin: str | None) -> dict[str, str]:
        """Return CORS response headers for an origin.

        Version: 0.1.0.
        """

        if origin is None:
            return {}
        if "*" not in self.allow_origins and origin not in self.allow_origins:
            return {}
        return {
            "access-control-allow-origin": "*" if "*" in self.allow_origins else origin,
            "access-control-allow-methods": ", ".join(self.allow_methods),
            "access-control-allow-headers": ", ".join(self.allow_headers),
        }


class CorsMiddleware:
    """HTTP middleware that applies a CORS policy.

    Example:
        ```python
        from kairos import Module, provide
        from kairos.security import CorsMiddleware, CorsPolicy

        @Module(
            providers=[
                provide(
                    CorsPolicy,
                    use_value=CorsPolicy(allow_origins=("https://app.example",)),
                )
            ],
            middlewares=[CorsMiddleware],
        )
        class AppModule:
            pass
        ```

    Version: 0.1.0.
    """

    def __init__(self, policy: CorsPolicy) -> None:
        """Create a CORS middleware.

        Version: 0.1.0.
        """

        self._policy = policy

    async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
        """Apply CORS headers and handle preflight requests.

        Version: 0.1.0.
        """

        headers = self._policy.headers_for_origin(request.headers.get("origin"))
        if request.method == "OPTIONS" and "access-control-request-method" in request.headers:
            return Response(
                status_code=204,
                headers=tuple(
                    (name.lower().encode(), value.encode()) for name, value in headers.items()
                ),
            )
        response = await call_next(request)
        for name, value in headers.items():
            response = response.with_header(name, value)
        return response
