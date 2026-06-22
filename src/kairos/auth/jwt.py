from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from time import time
from typing import cast


class JwtVerificationError(ValueError):
    """Raised when JWT verification fails.

    Version: 0.1.0.
    """


@dataclass(frozen=True, slots=True)
class JwtHeader:
    """Decoded JWT header.

    Version: 0.1.0.
    """

    values: dict[str, object]

    def algorithm(self) -> str | None:
        """Return the JWT algorithm.

        Version: 0.1.0.
        """

        value = self.values.get("alg")
        return value if isinstance(value, str) else None


@dataclass(frozen=True, slots=True)
class JwtClaims:
    """Decoded JWT claims without signature verification.

    Version: 0.1.0.
    """

    values: dict[str, object]

    def subject(self) -> str | None:
        """Return the subject claim.

        Version: 0.1.0.
        """

        value = self.values.get("sub")
        return value if isinstance(value, str) else None

    def expires_at(self) -> int | None:
        """Return the expiration timestamp.

        Version: 0.1.0.
        """

        value = self.values.get("exp")
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return int(value)
        return None


def decode_unverified_jwt(token: str) -> JwtClaims:
    """Decode JWT claims without verifying the signature.

    Version: 0.1.0.
    """

    parts = token.split(".")
    if len(parts) < 2:
        raise ValueError("JWT must contain at least header and payload segments.")
    return JwtClaims(values=_decode_json_segment(parts[1], segment_name="payload"))


def decode_unverified_jwt_header(token: str) -> JwtHeader:
    """Decode a JWT header without verifying the signature.

    Version: 0.1.0.
    """

    parts = token.split(".")
    if len(parts) < 2:
        raise ValueError("JWT must contain at least header and payload segments.")
    return JwtHeader(values=_decode_json_segment(parts[0], segment_name="header"))


def verify_hs256_jwt(
    token: str,
    secret: str | bytes,
    *,
    issuer: str | None = None,
    audience: str | None = None,
    leeway_seconds: int = 0,
    clock: Callable[[], float] = time,
) -> JwtClaims:
    """Verify an HS256 JWT signature and registered claims.

    Example:
        ```python
        from kairos.auth import verify_hs256_jwt

        claims = verify_hs256_jwt(
            token,
            "shared-secret",
            issuer="https://issuer.example",
            audience="orders-api",
        )
        ```

    Version: 0.1.0.
    """

    signing_input, expected_signature, header, claims = _parse_signed_jwt(token)
    if header.algorithm() != "HS256":
        raise JwtVerificationError("JWT algorithm must be HS256.")

    secret_bytes = secret.encode() if isinstance(secret, str) else secret
    actual_signature = hmac.new(secret_bytes, signing_input.encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(expected_signature, actual_signature):
        raise JwtVerificationError("JWT signature verification failed.")

    _verify_registered_claims(
        claims,
        issuer=issuer,
        audience=audience,
        leeway_seconds=leeway_seconds,
        now=int(clock()),
    )
    return claims


def _base64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    try:
        return base64.urlsafe_b64decode(f"{value}{padding}")
    except (binascii.Error, ValueError) as exc:
        raise ValueError("JWT segment is not valid base64url.") from exc


def _decode_json_segment(value: str, *, segment_name: str) -> dict[str, object]:
    decoded = json.loads(_base64url_decode(value).decode())
    if not isinstance(decoded, dict):
        raise ValueError(f"JWT {segment_name} must decode to an object.")
    return cast(dict[str, object], decoded)


def _parse_signed_jwt(token: str) -> tuple[str, bytes, JwtHeader, JwtClaims]:
    parts = token.split(".")
    if len(parts) != 3:
        raise JwtVerificationError("Signed JWT must contain header, payload, and signature.")
    header = JwtHeader(values=_decode_json_segment(parts[0], segment_name="header"))
    claims = JwtClaims(values=_decode_json_segment(parts[1], segment_name="payload"))
    signature = _base64url_decode(parts[2])
    return f"{parts[0]}.{parts[1]}", signature, header, claims


def _verify_registered_claims(
    claims: JwtClaims,
    *,
    issuer: str | None,
    audience: str | None,
    leeway_seconds: int,
    now: int,
) -> None:
    exp = claims.values.get("exp")
    if isinstance(exp, int | float) and now > int(exp) + leeway_seconds:
        raise JwtVerificationError("JWT has expired.")

    nbf = claims.values.get("nbf")
    if isinstance(nbf, int | float) and now + leeway_seconds < int(nbf):
        raise JwtVerificationError("JWT is not yet valid.")

    if issuer is not None and claims.values.get("iss") != issuer:
        raise JwtVerificationError("JWT issuer does not match.")

    if audience is not None and not _audience_matches(claims.values.get("aud"), audience):
        raise JwtVerificationError("JWT audience does not match.")


def _audience_matches(value: object, audience: str) -> bool:
    if isinstance(value, str):
        return value == audience
    if isinstance(value, Iterable) and not isinstance(value, bytes | str):
        values = cast(Iterable[object], value)
        return any(item == audience for item in values)
    return False
