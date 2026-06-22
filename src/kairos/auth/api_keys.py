from __future__ import annotations

from dataclasses import dataclass

from kairos.auth.oauth2 import extract_bearer_token
from kairos.auth.principals import Principal
from kairos.http.errors import HTTPException
from kairos.http.request import Request

PRINCIPAL_SCOPE_KEY = "kairos.principal"


class ApiKeyAuthenticationError(HTTPException):
    """HTTP error raised for failed API key authentication.

    Version: 0.1.0.
    """

    def __init__(self, *, header_name: str = "x-api-key") -> None:
        """Create an API key authentication error response.

        Version: 0.1.0.
        """

        super().__init__(
            401,
            {
                "code": "authentication_failed",
                "message": "Missing or invalid API key.",
            },
            headers={"www-authenticate": f'ApiKey header="{header_name}"'},
        )


@dataclass(frozen=True, slots=True)
class ApiKey:
    """API key credential.

    Version: 0.1.0.
    """

    value: str
    principal: Principal


class ApiKeyAuthenticator:
    """Static API key authenticator.

    Version: 0.1.0.
    """

    def __init__(self, keys: tuple[ApiKey, ...]) -> None:
        """Create an API key authenticator.

        Version: 0.1.0.
        """

        self._principals = {key.value: key.principal for key in keys}

    def authenticate(self, value: str | None) -> Principal | None:
        """Authenticate an API key value.

        Version: 0.1.0.
        """

        if value is None:
            return None
        return self._principals.get(value)


class ApiKeyGuard:
    """HTTP guard that authenticates requests with an API key.

    Example:
        ```python
        from kairos import Module, provide
        from kairos.auth import ApiKey, ApiKeyAuthenticator, ApiKeyGuard, Principal
        from kairos.http import Controller, Get

        principal = Principal(id="service-account", permissions=("orders:read",))

        @Controller("/orders")
        class OrdersController:
            @Get()
            def list_orders(self) -> dict[str, str]:
                return {"status": "ok"}

        @Module(
            providers=[
                provide(
                    ApiKeyAuthenticator,
                    use_value=ApiKeyAuthenticator((ApiKey("dev-key", principal),)),
                )
            ],
            guards=[ApiKeyGuard],
            controllers=[OrdersController],
        )
        class AppModule:
            pass
        ```

    Version: 0.1.0.
    """

    def __init__(
        self,
        authenticator: ApiKeyAuthenticator,
        *,
        header_name: str = "x-api-key",
    ) -> None:
        """Create an API key guard.

        Version: 0.1.0.
        """

        self._authenticator = authenticator
        self._header_name = header_name.lower()

    def __call__(self, request: Request) -> bool:
        """Authenticate the request and attach the principal to the scope.

        Version: 0.1.0.
        """

        credential = request.headers.get(self._header_name)
        if credential is None:
            credential = extract_bearer_token(request.headers.get("authorization"))
        principal = self._authenticator.authenticate(credential)
        if principal is None:
            raise ApiKeyAuthenticationError(header_name=self._header_name)
        request.scope[PRINCIPAL_SCOPE_KEY] = principal
        return True


def get_request_principal(request: Request) -> Principal | None:
    """Return the authenticated principal stored on a request.

    Version: 0.1.0.
    """

    value = request.scope.get(PRINCIPAL_SCOPE_KEY)
    return value if isinstance(value, Principal) else None
