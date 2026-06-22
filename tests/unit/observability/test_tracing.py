import asyncio

from kairos.http import Request, Response
from kairos.http.types import ASGIMessage
from kairos.observability import RequestIdInterceptor, get_request_id


async def receive() -> ASGIMessage:
    return {"type": "http.request", "body": b"", "more_body": False}


def test_request_id_interceptor_generates_and_exposes_request_id() -> None:
    request = Request(scope={"type": "http", "method": "GET", "path": "/"}, receive=receive)
    interceptor = RequestIdInterceptor(generator=lambda: "generated-id")

    async def call_next(next_request: Request) -> Response:
        assert get_request_id(next_request) == "generated-id"
        return Response.text("ok")

    response = asyncio.run(interceptor(request, call_next))

    assert (b"x-request-id", b"generated-id") in response.headers
    assert get_request_id(request) == "generated-id"


def test_request_id_interceptor_preserves_incoming_request_id() -> None:
    request = Request(
        scope={
            "type": "http",
            "method": "GET",
            "path": "/",
            "headers": [(b"x-request-id", b"incoming-id")],
        },
        receive=receive,
    )
    interceptor = RequestIdInterceptor(generator=lambda: "generated-id")

    async def call_next(_: Request) -> Response:
        return Response.text("ok")

    response = asyncio.run(interceptor(request, call_next))

    assert (b"x-request-id", b"incoming-id") in response.headers
    assert get_request_id(request) == "incoming-id"
