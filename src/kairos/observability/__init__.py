"""Observability public API.

Version: 0.1.0.
"""

from kairos.observability.errors import (
    DuplicateHealthCheckError,
    InvalidHealthCheckError,
    ObservabilityError,
)
from kairos.observability.health import (
    HealthCheck,
    HealthCheckResult,
    HealthRegistry,
    HealthReport,
    HealthStatus,
)
from kairos.observability.logging import JsonLogFormatter
from kairos.observability.metrics import (
    HttpServerMetricsInterceptor,
    InMemoryMetricSink,
    MetricEvent,
    MetricSink,
)
from kairos.observability.tracing import RequestIdInterceptor, get_request_id

__all__ = [
    "DuplicateHealthCheckError",
    "HealthCheck",
    "HealthCheckResult",
    "HealthRegistry",
    "HealthReport",
    "HealthStatus",
    "HttpServerMetricsInterceptor",
    "InMemoryMetricSink",
    "InvalidHealthCheckError",
    "JsonLogFormatter",
    "MetricEvent",
    "MetricSink",
    "ObservabilityError",
    "RequestIdInterceptor",
    "get_request_id",
]
