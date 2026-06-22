from kairos.http.asgi import KairosASGIApp, create_asgi_app
from kairos.http.exceptions import (
    DuplicateRouteError,
    HttpError,
    HTTPException,
    InvalidRouteError,
)
from kairos.http.requests import Request
from kairos.http.responses import Response, response_from_result
from kairos.http.routing import RadixRouter, RouteMatch, normalize_path


def test_planned_http_module_names_export_current_api() -> None:
    assert KairosASGIApp is not None
    assert create_asgi_app is not None
    assert DuplicateRouteError is not None
    assert HTTPException is not None
    assert HttpError is not None
    assert InvalidRouteError is not None
    assert Request is not None
    assert Response is not None
    assert response_from_result is not None
    assert RadixRouter is not None
    assert RouteMatch is not None
    assert normalize_path("health") == "/health"
