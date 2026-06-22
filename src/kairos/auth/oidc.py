from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import cast
from urllib.request import urlopen


@dataclass(frozen=True, slots=True)
class OpenIdConfiguration:
    """OpenID Connect provider metadata.

    Example:
        ```python
        from kairos.auth import fetch_openid_configuration

        metadata = fetch_openid_configuration("https://issuer.example")
        ```

    Version: 0.1.0.
    """

    issuer: str
    authorization_endpoint: str
    token_endpoint: str
    jwks_uri: str

    @classmethod
    def from_mapping(cls, values: Mapping[str, object]) -> OpenIdConfiguration:
        """Create provider metadata from a discovery document.

        Version: 0.1.0.
        """

        return cls(
            issuer=_required_string(values, "issuer"),
            authorization_endpoint=_required_string(values, "authorization_endpoint"),
            token_endpoint=_required_string(values, "token_endpoint"),
            jwks_uri=_required_string(values, "jwks_uri"),
        )


OidcDiscoveryFetcher = Callable[[str, float], Mapping[str, object]]


def fetch_openid_configuration(
    issuer: str,
    *,
    timeout: float = 5.0,
    fetch_json: OidcDiscoveryFetcher | None = None,
) -> OpenIdConfiguration:
    """Fetch an OpenID Connect discovery document.

    Example:
        ```python
        from kairos.auth import fetch_openid_configuration

        metadata = fetch_openid_configuration(
            "https://accounts.example.com",
            timeout=2.0,
        )
        ```

    Version: 0.1.0.
    """

    discovery_url = f"{issuer.rstrip('/')}/.well-known/openid-configuration"
    loader = fetch_json or _fetch_json
    return OpenIdConfiguration.from_mapping(loader(discovery_url, timeout))


def _fetch_json(url: str, timeout: float) -> Mapping[str, object]:
    with urlopen(url, timeout=timeout) as response:
        values = json.loads(response.read().decode())
    if not isinstance(values, dict):
        raise ValueError("OIDC discovery document must decode to an object.")
    return cast(dict[str, object], values)


def _required_string(values: Mapping[str, object], key: str) -> str:
    value = values.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"OIDC discovery document is missing {key!r}.")
    return value
