from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar, cast

from kairos.core._metadata import get_metadata, set_metadata
from kairos.http.errors import InvalidRouteError

T = TypeVar("T", bound=type[object])
RouteHandler = TypeVar("RouteHandler", bound=Callable[..., object])


@dataclass(frozen=True, slots=True)
class ControllerDefinition:
    """Immutable metadata for an HTTP controller.

    Version: 0.1.0.
    """

    prefix: str


@dataclass(frozen=True, slots=True)
class RouteDefinition:
    """Immutable metadata for an HTTP route handler.

    Version: 0.1.0.
    """

    method: str
    path: str


@dataclass(frozen=True, slots=True)
class GuardDefinition:
    """Immutable metadata for HTTP guard declarations.

    Version: 0.1.0.
    """

    guards: tuple[object, ...]


@dataclass(frozen=True, slots=True)
class FilterDefinition:
    """Immutable metadata for HTTP exception filter declarations.

    Version: 0.1.0.
    """

    filters: tuple[object, ...]


@dataclass(frozen=True, slots=True)
class InterceptorDefinition:
    """Immutable metadata for HTTP interceptor declarations.

    Version: 0.1.0.
    """

    interceptors: tuple[object, ...]


def Controller(prefix: str = "") -> Callable[[T], T]:
    """Declare a class as an HTTP controller.

    Version: 0.1.0.
    """

    def decorate(controller_class: T) -> T:
        set_metadata(
            controller_class,
            "__kairos_controller__",
            ControllerDefinition(prefix=prefix),
        )
        return controller_class

    return decorate


def UseInterceptors(*interceptors: object) -> Callable[[T | RouteHandler], T | RouteHandler]:
    """Attach HTTP interceptors to a controller or route handler.

    Version: 0.1.0.
    """

    def decorate(target: T | RouteHandler) -> T | RouteHandler:
        existing = get_interceptor_definitions(target)
        _set_metadata(
            target,
            "__kairos_interceptors__",
            InterceptorDefinition((*existing, *interceptors)),
        )
        return target

    return decorate


def UseGuards(*guards: object) -> Callable[[T | RouteHandler], T | RouteHandler]:
    """Attach HTTP guards to a controller or route handler.

    Version: 0.1.0.
    """

    def decorate(target: T | RouteHandler) -> T | RouteHandler:
        existing = get_guard_definitions(target)
        _set_metadata(target, "__kairos_guards__", GuardDefinition((*existing, *guards)))
        return target

    return decorate


def UseFilters(*filters: object) -> Callable[[T | RouteHandler], T | RouteHandler]:
    """Attach HTTP exception filters to a controller or route handler.

    Version: 0.1.0.
    """

    def decorate(target: T | RouteHandler) -> T | RouteHandler:
        existing = get_filter_definitions(target)
        _set_metadata(target, "__kairos_filters__", FilterDefinition((*existing, *filters)))
        return target

    return decorate


def Get(path: str = "") -> Callable[[RouteHandler], RouteHandler]:
    """Declare an HTTP GET route.

    Version: 0.1.0.
    """

    return route("GET", path)


def Post(path: str = "") -> Callable[[RouteHandler], RouteHandler]:
    """Declare an HTTP POST route.

    Version: 0.1.0.
    """

    return route("POST", path)


def Put(path: str = "") -> Callable[[RouteHandler], RouteHandler]:
    """Declare an HTTP PUT route.

    Version: 0.1.0.
    """

    return route("PUT", path)


def Patch(path: str = "") -> Callable[[RouteHandler], RouteHandler]:
    """Declare an HTTP PATCH route.

    Version: 0.1.0.
    """

    return route("PATCH", path)


def Delete(path: str = "") -> Callable[[RouteHandler], RouteHandler]:
    """Declare an HTTP DELETE route.

    Version: 0.1.0.
    """

    return route("DELETE", path)


def route(method: str, path: str) -> Callable[[RouteHandler], RouteHandler]:
    """Declare an HTTP route for a handler.

    Version: 0.1.0.
    """

    route_definition = RouteDefinition(method=method.upper(), path=path)

    def decorate(route_handler: RouteHandler) -> RouteHandler:
        existing_routes = get_route_definitions(route_handler)
        set_metadata(route_handler, "__kairos_routes__", (*existing_routes, route_definition))
        return route_handler

    return decorate


def get_controller_definition(controller_class: type[object]) -> ControllerDefinition:
    """Return the HTTP controller definition for a decorated class.

    Version: 0.1.0.
    """

    definition = getattr(controller_class, "__kairos_controller__", None)
    if not isinstance(definition, ControllerDefinition):
        controller_name = getattr(controller_class, "__name__", repr(controller_class))
        raise InvalidRouteError(
            f"{controller_name} is not a Kairos HTTP controller. "
            "Decorate the class with @Controller(...) before registering routes."
        )
    return definition


def get_route_definitions(route_handler: object) -> tuple[RouteDefinition, ...]:
    """Return HTTP route definitions for a decorated handler.

    Version: 0.1.0.
    """

    routes = getattr(route_handler, "__kairos_routes__", ())
    if not isinstance(routes, tuple):
        return ()
    candidates = cast(tuple[object, ...], routes)
    route_definitions: list[RouteDefinition] = []
    for candidate in candidates:
        if isinstance(candidate, RouteDefinition):
            route_definitions.append(candidate)
    return tuple(route_definitions)


def get_guard_definitions(target: object) -> tuple[object, ...]:
    """Return guards attached to a controller or route handler.

    Version: 0.1.0.
    """

    definition = _get_metadata(target, "__kairos_guards__")
    if isinstance(definition, GuardDefinition):
        return definition.guards
    return ()


def get_filter_definitions(target: object) -> tuple[object, ...]:
    """Return exception filters attached to a controller or route handler.

    Version: 0.1.0.
    """

    definition = _get_metadata(target, "__kairos_filters__")
    if isinstance(definition, FilterDefinition):
        return definition.filters
    return ()


def get_interceptor_definitions(target: object) -> tuple[object, ...]:
    """Return interceptors attached to a controller or route handler.

    Version: 0.1.0.
    """

    definition = _get_metadata(target, "__kairos_interceptors__")
    if isinstance(definition, InterceptorDefinition):
        return definition.interceptors
    return ()


def _get_metadata(target: object, name: str) -> object:
    return get_metadata(target, name)


def _set_metadata(target: object, name: str, value: object) -> None:
    set_metadata(target, name, value)
