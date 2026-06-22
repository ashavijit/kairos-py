"""Authentication public API.

Version: 0.1.0.
"""

from kairos.auth.api_keys import (
    ApiKey,
    ApiKeyAuthenticationError,
    ApiKeyAuthenticator,
    ApiKeyGuard,
    get_request_principal,
)
from kairos.auth.jwt import (
    JwtClaims,
    JwtHeader,
    JwtVerificationError,
    decode_unverified_jwt,
    decode_unverified_jwt_header,
    verify_hs256_jwt,
)
from kairos.auth.oauth2 import DEFAULT_AUTH_SCHEME, OAuth2Token, extract_bearer_token
from kairos.auth.oidc import OpenIdConfiguration, fetch_openid_configuration
from kairos.auth.permissions import (
    AuthenticationRequiredError,
    AuthorizationError,
    PermissionDeniedError,
    PermissionGuard,
    has_permission,
    require_permission,
    require_permissions,
)
from kairos.auth.principals import ANONYMOUS_PRINCIPAL, Principal

__all__ = [
    "ANONYMOUS_PRINCIPAL",
    "DEFAULT_AUTH_SCHEME",
    "ApiKey",
    "ApiKeyAuthenticationError",
    "ApiKeyAuthenticator",
    "ApiKeyGuard",
    "AuthenticationRequiredError",
    "AuthorizationError",
    "JwtClaims",
    "JwtHeader",
    "JwtVerificationError",
    "OAuth2Token",
    "OpenIdConfiguration",
    "PermissionDeniedError",
    "PermissionGuard",
    "Principal",
    "decode_unverified_jwt",
    "decode_unverified_jwt_header",
    "extract_bearer_token",
    "fetch_openid_configuration",
    "get_request_principal",
    "has_permission",
    "require_permission",
    "require_permissions",
    "verify_hs256_jwt",
]
