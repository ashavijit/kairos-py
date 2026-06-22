from __future__ import annotations

import pytest

from kairos.http import DuplicateRouteError, InvalidRouteError, RadixRouter
from kairos.http.router import compile_route_segments, normalize_path, split_path


def endpoint(**params: str) -> dict[str, str]:
    return params


def test_radix_router_matches_static_routes() -> None:
    router = RadixRouter()
    router.add("GET", "/health", endpoint)

    route_match = router.match("GET", "/health")

    assert route_match is not None
    assert route_match.endpoint is endpoint
    assert route_match.params == {}


def test_radix_router_matches_parameter_routes() -> None:
    router = RadixRouter()
    router.add("GET", "/users/{user_id}", endpoint)

    route_match = router.match("GET", "/users/42")

    assert route_match is not None
    assert route_match.params == {"user_id": "42"}


def test_radix_router_prefers_static_routes_over_parameter_routes() -> None:
    router = RadixRouter()
    router.add("GET", "/users/{user_id}", endpoint)
    router.add("GET", "/users/me", endpoint)

    route_match = router.match("GET", "/users/me")

    assert route_match is not None
    assert route_match.params == {}


def test_radix_router_matches_wildcard_routes() -> None:
    router = RadixRouter()
    router.add("GET", "/assets/*path", endpoint)

    route_match = router.match("GET", "/assets/css/app.css")

    assert route_match is not None
    assert route_match.params == {"path": "css/app.css"}


def test_radix_router_partitions_routes_by_method() -> None:
    router = RadixRouter()
    router.add("POST", "/users", endpoint)

    assert router.match("GET", "/users") is None
    assert router.allowed_methods("/users") == ("POST",)


def test_radix_router_rejects_duplicate_routes() -> None:
    router = RadixRouter()
    router.add("GET", "/health", endpoint)

    with pytest.raises(DuplicateRouteError):
        router.add("GET", "/health/", endpoint)


def test_radix_router_rejects_non_terminal_wildcard() -> None:
    with pytest.raises(InvalidRouteError):
        compile_route_segments("/assets/*path/edit")


def test_path_helpers_normalize_consistently() -> None:
    assert normalize_path("") == "/"
    assert normalize_path("users/") == "/users"
    assert split_path("/users/42") == ("users", "42")
