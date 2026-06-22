from __future__ import annotations

from collections.abc import Iterable

from kairos.testing.application import TestApplication, create_test_application
from kairos.testing.http import HTTPTestClient


def create_http_test_client(
    root_module: type[object],
    *,
    provider_overrides: Iterable[object] = (),
) -> HTTPTestClient:
    """Create an HTTP test client from a root module.

    Version: 0.1.0.
    """

    test_application = create_test_application(
        root_module,
        provider_overrides=provider_overrides,
    )
    return HTTPTestClient(test_application.asgi())


def create_application_fixture(
    root_module: type[object],
    *,
    provider_overrides: Iterable[object] = (),
) -> TestApplication:
    """Create a reusable test application fixture value.

    Version: 0.1.0.
    """

    return create_test_application(root_module, provider_overrides=provider_overrides)
