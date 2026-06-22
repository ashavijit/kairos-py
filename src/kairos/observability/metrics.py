from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from time import perf_counter
from typing import Protocol

from kairos.http.middleware import RequestHandler
from kairos.http.request import Request
from kairos.http.response import Response


@dataclass(frozen=True, slots=True)
class MetricEvent:
    """Single metric observation.

    Version: 0.1.0.
    """

    name: str
    value: float
    unit: str
    tags: Mapping[str, str] = field(default_factory=lambda: {})


class MetricSink(Protocol):
    """Metric sink contract.

    Version: 0.1.0.
    """

    def record(self, event: MetricEvent) -> None:
        """Record one metric event.

        Version: 0.1.0.
        """


class InMemoryMetricSink:
    """In-memory metric sink for tests and local diagnostics.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty metric sink.

        Version: 0.1.0.
        """

        self._events: list[MetricEvent] = []

    def record(self, event: MetricEvent) -> None:
        """Record one metric event.

        Version: 0.1.0.
        """

        self._events.append(event)

    def events(self) -> tuple[MetricEvent, ...]:
        """Return recorded metric events.

        Version: 0.1.0.
        """

        return tuple(self._events)

    def clear(self) -> None:
        """Remove recorded metric events.

        Version: 0.1.0.
        """

        self._events.clear()


class HttpServerMetricsInterceptor:
    """HTTP interceptor that records request duration.

    Version: 0.1.0.
    """

    def __init__(
        self,
        sink: MetricSink,
        clock: Callable[[], float] = perf_counter,
    ) -> None:
        """Create an HTTP metrics interceptor.

        Version: 0.1.0.
        """

        self._sink = sink
        self._clock = clock

    async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
        """Record request duration around the next handler.

        Version: 0.1.0.
        """

        started_at = self._clock()
        try:
            response = await call_next(request)
        except Exception as exc:
            self._record(
                request=request,
                duration_seconds=self._clock() - started_at,
                status_code=500,
                exception=type(exc).__name__,
            )
            raise
        self._record(
            request=request,
            duration_seconds=self._clock() - started_at,
            status_code=response.status_code,
            exception=None,
        )
        return response

    def _record(
        self,
        *,
        request: Request,
        duration_seconds: float,
        status_code: int,
        exception: str | None,
    ) -> None:
        tags = {
            "method": request.method,
            "path": request.path,
            "status_code": str(status_code),
        }
        if exception is not None:
            tags["exception"] = exception
        self._sink.record(
            MetricEvent(
                name="http.server.request.duration",
                value=duration_seconds,
                unit="seconds",
                tags=tags,
            )
        )
