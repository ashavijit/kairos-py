import base64
import hashlib
import hmac
import json

import pytest

from kairos.auth import (
    DEFAULT_AUTH_SCHEME,
    ApiKey,
    ApiKeyAuthenticationError,
    ApiKeyAuthenticator,
    AuthorizationError,
    JwtVerificationError,
    OAuth2Token,
    OpenIdConfiguration,
    Principal,
    decode_unverified_jwt,
    decode_unverified_jwt_header,
    extract_bearer_token,
    fetch_openid_configuration,
    has_permission,
    require_permission,
    verify_hs256_jwt,
)


def test_api_key_authenticator_returns_principal() -> None:
    principal = Principal(id="user-1", permissions=("orders:read",))
    authenticator = ApiKeyAuthenticator((ApiKey("key-1", principal),))

    assert authenticator.authenticate("key-1") == principal
    assert authenticator.authenticate("missing") is None


def test_permissions_validate_principal_permissions() -> None:
    principal = Principal(id="user-1", permissions=("orders:read",))

    assert has_permission(principal, "orders:read")

    with pytest.raises(AuthorizationError):
        require_permission(principal, "orders:write")


def test_decode_unverified_jwt_returns_claims() -> None:
    header = _segment({"alg": "none"})
    payload = _segment({"sub": "user-1"})

    claims = decode_unverified_jwt(f"{header}.{payload}.")

    assert claims.subject() == "user-1"
    assert decode_unverified_jwt_header(f"{header}.{payload}.").algorithm() == "none"


def test_verify_hs256_jwt_validates_signature_and_registered_claims() -> None:
    token = _jwt(
        {"alg": "HS256", "typ": "JWT"},
        {
            "sub": "user-1",
            "iss": "https://issuer.example",
            "aud": "orders-api",
            "exp": 2_000,
        },
        secret="secret",
    )

    claims = verify_hs256_jwt(
        token,
        "secret",
        issuer="https://issuer.example",
        audience="orders-api",
        clock=lambda: 1_000.0,
    )

    assert claims.subject() == "user-1"
    with pytest.raises(JwtVerificationError):
        verify_hs256_jwt(token, "wrong-secret", clock=lambda: 1_000.0)
    with pytest.raises(JwtVerificationError):
        verify_hs256_jwt(token, "secret", audience="billing-api", clock=lambda: 1_000.0)


def test_oauth_and_oidc_value_objects() -> None:
    assert extract_bearer_token("Bearer token-value") == "token-value"
    assert extract_bearer_token("Basic value") is None
    token = OAuth2Token(access_token="token-value", scopes=("read",))
    oidc = OpenIdConfiguration(
        issuer="https://issuer.example",
        authorization_endpoint="https://issuer.example/auth",
        token_endpoint="https://issuer.example/token",
        jwks_uri="https://issuer.example/jwks",
    )

    assert token.token_type == DEFAULT_AUTH_SCHEME
    assert oidc.issuer == "https://issuer.example"


def test_fetch_openid_configuration_uses_discovery_document() -> None:
    captured: list[tuple[str, float]] = []

    def fetch_json(url: str, timeout: float) -> dict[str, object]:
        captured.append((url, timeout))
        return {
            "issuer": "https://issuer.example",
            "authorization_endpoint": "https://issuer.example/auth",
            "token_endpoint": "https://issuer.example/token",
            "jwks_uri": "https://issuer.example/jwks",
        }

    metadata = fetch_openid_configuration(
        "https://issuer.example/",
        timeout=2.0,
        fetch_json=fetch_json,
    )

    assert captured == [("https://issuer.example/.well-known/openid-configuration", 2.0)]
    assert metadata.jwks_uri == "https://issuer.example/jwks"


def test_api_key_authentication_error_has_structured_response() -> None:
    error = ApiKeyAuthenticationError(header_name="x-service-key")

    assert error.status_code == 401
    assert error.detail == {
        "code": "authentication_failed",
        "message": "Missing or invalid API key.",
    }
    assert error.headers["www-authenticate"] == 'ApiKey header="x-service-key"'


def _segment(payload: dict[str, object]) -> str:
    encoded = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
    return encoded.rstrip("=")


def _jwt(header: dict[str, object], payload: dict[str, object], *, secret: str) -> str:
    signing_input = f"{_segment(header)}.{_segment(payload)}"
    signature = hmac.new(secret.encode(), signing_input.encode(), hashlib.sha256).digest()
    return f"{signing_input}.{_encode(signature)}"


def _encode(payload: bytes) -> str:
    encoded = base64.urlsafe_b64encode(payload).decode()
    return encoded.rstrip("=")
