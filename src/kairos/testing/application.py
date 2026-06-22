from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import overload

from kairos.core import KairosApplication
from kairos.http import KairosASGIApp
from kairos.http.app import build_route_request_handler
from kairos.http.controllers import build_http_router
from kairos.http.filters import build_exception_filter_chain
from kairos.http.guards import build_guarded_handler
from kairos.http.interceptors import build_interceptor_stack
from kairos.http.middleware import build_middleware_stack
from kairos.testing.http import HTTPTestClient


@dataclass(frozen=True, slots=True)
class TestApplication:
    """Test harness for Kairos applications.

    Version: 0.1.0.
    """

    application: KairosApplication

    @overload
    def resolve[T](self, token: object, expected_type: type[T]) -> T: ...

    @overload
    def resolve(self, token: object, expected_type: None = None) -> object: ...

    def resolve[T](self, token: object, expected_type: type[T] | None = None) -> T | object:
        """Resolve a dependency from the test application.

        Version: 0.1.0.
        """

        return self.application.resolve(token, expected_type)

    def asgi(self) -> KairosASGIApp:
        """Create an ASGI app from the test application.

        Version: 0.1.0.
        """

        router = build_http_router(
            self.application.module_graph.controllers,
            container=self.application.container,
        )
        route_handler = build_interceptor_stack(
            self.application.module_graph.interceptors,
            container=self.application.container,
            endpoint=build_route_request_handler(router),
        )
        route_handler = build_guarded_handler(
            self.application.module_graph.guards,
            container=self.application.container,
            endpoint=route_handler,
        )
        return KairosASGIApp(
            application=self.application,
            router=router,
            dispatch=build_middleware_stack(
                self.application.module_graph.middlewares,
                container=self.application.container,
                endpoint=route_handler,
            ),
            exception_filters=build_exception_filter_chain(
                self.application.module_graph.filters,
                container=self.application.container,
            ),
        )

    def http_client(self) -> HTTPTestClient:
        """Create an in-process HTTP test client.

        Version: 0.1.0.
        """

        return HTTPTestClient(self.asgi())


def create_test_application(
    root_module: type[object],
    *,
    provider_overrides: Iterable[object] = (),
) -> TestApplication:
    """Create a test application with optional provider overrides.

    Version: 0.1.0.
    """

    application = KairosApplication.create(root_module)
    for provider in provider_overrides:
        application.container.override(provider)
    return TestApplication(application=application)
