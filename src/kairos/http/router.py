from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum

from kairos.http.errors import DuplicateRouteError, InvalidRouteError

RouteEndpoint = Callable[..., object]


class SegmentKind(Enum):
    STATIC = "static"
    PARAM = "param"
    WILDCARD = "wildcard"


@dataclass(frozen=True, slots=True)
class RouteMatch:
    """Result of a successful radix-tree route match.

    Version: 0.1.0.
    """

    endpoint: RouteEndpoint
    params: dict[str, str]


@dataclass(frozen=True, slots=True)
class RouteSegment:
    """Compiled HTTP route segment.

    Version: 0.1.0.
    """

    kind: SegmentKind
    value: str


@dataclass(slots=True)
class RadixNode:
    static_children: dict[str, RadixNode] = field(default_factory=lambda: {})
    param_child: RadixNode | None = None
    param_name: str | None = None
    wildcard_child: RadixNode | None = None
    wildcard_name: str | None = None
    endpoint: RouteEndpoint | None = None
    route_path: str | None = None


class RadixRouter:
    """HTTP router backed by a method-partitioned radix tree.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty radix router.

        Version: 0.1.0.
        """

        self._method_roots: dict[str, RadixNode] = {}

    def add(self, method: str, path: str, endpoint: RouteEndpoint) -> None:
        """Register a route endpoint.

        Version: 0.1.0.
        """

        normalized_method = method.upper()
        normalized_path = normalize_path(path)
        node = self._method_roots.setdefault(normalized_method, RadixNode())
        for segment in compile_route_segments(normalized_path):
            node = _descend_or_create(node, segment)
        if node.endpoint is not None:
            raise DuplicateRouteError(
                f"Route {normalized_method} {normalized_path} is already registered."
            )
        node.endpoint = endpoint
        node.route_path = normalized_path

    def match(self, method: str, path: str) -> RouteMatch | None:
        """Match a request method and path.

        Version: 0.1.0.
        """

        node = self._method_roots.get(method.upper())
        if node is None:
            return None
        return _match_node(node, split_path(path), 0, {})

    def allowed_methods(self, path: str) -> tuple[str, ...]:
        """Return methods registered for a request path.

        Version: 0.1.0.
        """

        matches = [
            method
            for method, node in self._method_roots.items()
            if _match_node(node, split_path(path), 0, {}) is not None
        ]
        return tuple(sorted(matches))


def normalize_path(path: str) -> str:
    """Normalize an HTTP route path.

    Version: 0.1.0.
    """

    if not path:
        return "/"
    normalized = f"/{path.strip('/')}"
    return normalized.rstrip("/") or "/"


def compile_route_segments(path: str) -> tuple[RouteSegment, ...]:
    """Compile a route pattern into radix-tree segments.

    Version: 0.1.0.
    """

    segments: list[RouteSegment] = []
    for segment in split_path(path):
        compiled = _compile_segment(segment)
        if segments and segments[-1].kind is SegmentKind.WILDCARD:
            raise InvalidRouteError("Wildcard route segments must be terminal.")
        segments.append(compiled)
    return tuple(segments)


def split_path(path: str) -> tuple[str, ...]:
    """Split a request or route path into normalized path segments.

    Version: 0.1.0.
    """

    normalized = normalize_path(path)
    if normalized == "/":
        return ()
    return tuple(segment for segment in normalized.strip("/").split("/") if segment)


def _compile_segment(segment: str) -> RouteSegment:
    if segment.startswith(":"):
        name = segment[1:]
        if not name:
            raise InvalidRouteError("Route parameter name cannot be empty.")
        return RouteSegment(kind=SegmentKind.PARAM, value=name)
    if segment.startswith("*"):
        name = segment[1:]
        if not name:
            raise InvalidRouteError("Wildcard parameter name cannot be empty.")
        return RouteSegment(kind=SegmentKind.WILDCARD, value=name)
    if segment.startswith("{") and segment.endswith("}"):
        name = segment[1:-1]
        if not name:
            raise InvalidRouteError("Route parameter name cannot be empty.")
        return RouteSegment(kind=SegmentKind.PARAM, value=name)
    return RouteSegment(kind=SegmentKind.STATIC, value=segment)


def _descend_or_create(node: RadixNode, segment: RouteSegment) -> RadixNode:
    if segment.kind is SegmentKind.STATIC:
        return node.static_children.setdefault(segment.value, RadixNode())
    if segment.kind is SegmentKind.PARAM:
        if node.param_child is None:
            node.param_child = RadixNode()
            node.param_name = segment.value
        if node.param_name != segment.value:
            raise InvalidRouteError(
                f"Conflicting route parameter names: {node.param_name} and {segment.value}."
            )
        return node.param_child
    if node.wildcard_child is None:
        node.wildcard_child = RadixNode()
        node.wildcard_name = segment.value
    if node.wildcard_name != segment.value:
        raise InvalidRouteError(
            f"Conflicting wildcard parameter names: {node.wildcard_name} and {segment.value}."
        )
    return node.wildcard_child


def _match_node(
    node: RadixNode,
    segments: tuple[str, ...],
    index: int,
    params: dict[str, str],
) -> RouteMatch | None:
    if index == len(segments):
        if node.endpoint is None:
            return None
        return RouteMatch(endpoint=node.endpoint, params=params)

    segment = segments[index]
    static_child = node.static_children.get(segment)
    if static_child is not None:
        static_match = _match_node(static_child, segments, index + 1, params)
        if static_match is not None:
            return static_match

    if node.param_child is not None and node.param_name is not None:
        param_params = {**params, node.param_name: segment}
        param_match = _match_node(node.param_child, segments, index + 1, param_params)
        if param_match is not None:
            return param_match

    if node.wildcard_child is not None and node.wildcard_name is not None:
        wildcard_params = {**params, node.wildcard_name: "/".join(segments[index:])}
        if node.wildcard_child.endpoint is None:
            return None
        return RouteMatch(endpoint=node.wildcard_child.endpoint, params=wildcard_params)

    return None
