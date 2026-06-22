from __future__ import annotations

from kairos.auth.api_keys import get_request_principal
from kairos.auth.principals import Principal
from kairos.http.errors import HTTPException
from kairos.http.request import Request


class AuthorizationError(PermissionError):
    """Raised when a principal does not have required permissions.

    Version: 0.1.0.
    """


class AuthenticationRequiredError(HTTPException):
    """HTTP error raised when a route requires an authenticated principal.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an authentication-required error response.

        Version: 0.1.0.
        """

        super().__init__(
            401,
            {
                "code": "authentication_required",
                "message": "Authentication is required for this route.",
            },
            headers={"www-authenticate": "ApiKey"},
        )


class PermissionDeniedError(HTTPException):
    """HTTP error raised when a principal lacks route permissions.

    Version: 0.1.0.
    """

    def __init__(self, permissions: tuple[str, ...]) -> None:
        """Create a permission-denied error response.

        Version: 0.1.0.
        """

        super().__init__(
            403,
            {
                "code": "permission_denied",
                "message": "The authenticated principal lacks required permissions.",
                "permissions": permissions,
            },
        )


class PermissionGuard:
    """HTTP guard that requires permissions on an authenticated principal.

    Example:
        ```python
        from kairos import Module
        from kairos.auth import ApiKeyGuard, require_permissions

        @Module(
            guards=[
                ApiKeyGuard,
                require_permissions("orders:read"),
            ],
        )
        class AppModule:
            pass
        ```

    Version: 0.1.0.
    """

    def __init__(self, *permissions: str) -> None:
        """Create a permission guard.

        Version: 0.1.0.
        """

        if not permissions:
            raise ValueError("PermissionGuard requires at least one permission.")
        self._permissions = tuple(permissions)

    def __call__(self, request: Request) -> bool:
        """Require the request principal to have every configured permission.

        Version: 0.1.0.
        """

        principal = get_request_principal(request)
        if principal is None:
            raise AuthenticationRequiredError()
        if all(has_permission(principal, permission) for permission in self._permissions):
            return True
        raise PermissionDeniedError(self._permissions)


def has_permission(principal: Principal, permission: str) -> bool:
    """Return whether a principal has a permission.

    Version: 0.1.0.
    """

    return permission in principal.permissions or "*" in principal.permissions


def require_permission(principal: Principal, permission: str) -> None:
    """Require a permission for a principal.

    Version: 0.1.0.
    """

    if not has_permission(principal, permission):
        raise AuthorizationError(
            f"Principal {principal.id!r} is missing permission {permission!r}."
        )


def require_permissions(*permissions: str) -> PermissionGuard:
    """Create an HTTP guard requiring one or more permissions.

    Version: 0.1.0.
    """

    return PermissionGuard(*permissions)
