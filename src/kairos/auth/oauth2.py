from __future__ import annotations

from dataclasses import dataclass

DEFAULT_AUTH_SCHEME = "Bearer"


@dataclass(frozen=True, slots=True)
class OAuth2Token:
    """OAuth2 bearer token.

    Version: 0.1.0.
    """

    access_token: str
    token_type: str = DEFAULT_AUTH_SCHEME
    expires_in: int | None = None
    scopes: tuple[str, ...] = ()


def extract_bearer_token(authorization_header: str | None) -> str | None:
    """Extract a bearer token from an Authorization header.

    Version: 0.1.0.
    """

    if authorization_header is None:
        return None
    scheme, separator, token = authorization_header.partition(" ")
    if not separator or scheme.lower() != "bearer" or not token:
        return None
    return token
