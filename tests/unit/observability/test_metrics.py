import asyncio

import pytest

from kairos.http import Request, Response
from kairos.http.types import ASGIMessage
from kairos.observability import (
    HttpServerMetricsInterceptor,
    InMemoryMetricSink,
    MetricEvent,
)


async def receive() -> ASGIMessage:
    return {"type": "http.request", "body": b"", "more_body": False}


def request() -> Request:
    return Request(scope={"type": "http", "method": "GET", "path": "/health"}, receive=receive)


def test_in_memory_metric_sink_records_events() -> None:
    sink = InMemoryMetricSink()
    event = MetricEvent(name="custom.count", value=1, unit="count", tags={"name": "test"})

    sink.record(event)

    assert sink.events() == (event,)
    sink.clear()
    assert sink.events() == ()


def test_http_server_metrics_interceptor_records_duration() -> None:
    sink = InMemoryMetricSink()
    values = iter([1.0, 1.025])
    interceptor = HttpServerMetricsInterceptor(sink, clock=lambda: next(values))

    async def call_next(_: Request) -> Response:
        return Response.json({"status": "ok"}, status_code=201)

    response = asyncio.run(interceptor(request(), call_next))
    event = sink.events()[0]

    assert response.status_code == 201
    assert event.name == "http.server.request.duration"
    assert event.value == pytest.approx(0.025)
    assert event.tags == {
        "method": "GET",
        "path": "/health",
        "status_code": "201",
    }


def test_http_server_metrics_interceptor_records_exception() -> None:
    sink = InMemoryMetricSink()
    values = iter([2.0, 2.25])
    interceptor = HttpServerMetricsInterceptor(sink, clock=lambda: next(values))

    async def call_next(_: Request) -> Response:
        raise RuntimeError("offline")

    with pytest.raises(RuntimeError, match="offline"):
        asyncio.run(interceptor(request(), call_next))

    event = sink.events()[0]
    assert event.value == pytest.approx(0.25)
    assert event.tags == {
        "method": "GET",
        "path": "/health",
        "status_code": "500",
        "exception": "RuntimeError",
    }
