import asyncio

from kairos import Module, provide
from kairos.http import Controller, Get, KairosASGIApp, Request, Response, create_asgi_app
from kairos.http.types import ASGIMessage
from kairos.observability import (
    HttpServerMetricsInterceptor,
    InMemoryMetricSink,
    MetricSink,
    RequestIdInterceptor,
    get_request_id,
)


def run_http(
    app: KairosASGIApp,
    method: str,
    path: str,
    headers: list[tuple[bytes, bytes]] | None = None,
) -> list[ASGIMessage]:
    messages: list[ASGIMessage] = []

    async def receive() -> ASGIMessage:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: ASGIMessage) -> None:
        messages.append(message)

    asyncio.run(
        app(
            {
                "type": "http",
                "method": method,
                "path": path,
                "headers": headers or [],
            },
            receive,
            send,
        )
    )
    return messages


def test_request_id_interceptor_runs_as_module_interceptor() -> None:
    class FixedRequestIdInterceptor(RequestIdInterceptor):
        def __init__(self) -> None:
            super().__init__(generator=lambda: "fixed-id")

    @Controller("/trace")
    class TraceController:
        @Get()
        def trace(self, request: Request) -> dict[str, str | None]:
            return {"request_id": get_request_id(request)}

    @Module(interceptors=[FixedRequestIdInterceptor], controllers=[TraceController])
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/trace")
    headers = messages[0]["headers"]

    assert isinstance(headers, list)
    assert (b"x-request-id", b"fixed-id") in headers
    assert messages[1]["body"] == b'{"request_id":"fixed-id"}'


def test_metrics_interceptor_runs_as_module_interceptor() -> None:
    sink = InMemoryMetricSink()

    @Controller("/health")
    class HealthController:
        @Get()
        def check(self) -> Response:
            return Response.json({"status": "ok"}, status_code=202)

    @Module(
        providers=[provide(MetricSink, use_value=sink)],
        interceptors=[HttpServerMetricsInterceptor],
        controllers=[HealthController],
    )
    class AppModule:
        pass

    messages = run_http(create_asgi_app(AppModule), "GET", "/health")
    event = sink.events()[0]

    assert messages[0]["status"] == 202
    assert event.name == "http.server.request.duration"
    assert event.tags == {
        "method": "GET",
        "path": "/health",
        "status_code": "202",
    }
