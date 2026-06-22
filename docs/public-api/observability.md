# Observability

Public API version: `0.1.0`.

Observability APIs cover health checks, metrics, request IDs, and JSON log formatting.

## Health Checks

```python
import asyncio

from kairos.observability import HealthCheckResult, HealthRegistry


registry = HealthRegistry()
registry.register("database", lambda: HealthCheckResult.pass_("database"))

report = asyncio.run(registry.check_all())
assert report.as_dict()["status"] == "pass"
```

## Request IDs

```python
from kairos import Module
from kairos.observability import RequestIdInterceptor


@Module(interceptors=[RequestIdInterceptor])
class AppModule:
    pass
```

## Metrics

```python
from kairos import Module, provide
from kairos.observability import HttpServerMetricsInterceptor, InMemoryMetricSink, MetricSink


metric_sink = InMemoryMetricSink()


@Module(
    providers=[provide(MetricSink, use_value=metric_sink)],
    interceptors=[HttpServerMetricsInterceptor],
)
class AppModule:
    pass
```

## Logging

```python
import logging

from kairos.observability import JsonLogFormatter


handler = logging.StreamHandler()
handler.setFormatter(JsonLogFormatter())
```

## Public API

- `HealthStatus`
- `HealthCheck`
- `HealthCheckResult`
- `HealthReport`
- `HealthRegistry`
- `MetricEvent`
- `MetricSink`
- `InMemoryMetricSink`
- `HttpServerMetricsInterceptor`
- `RequestIdInterceptor`
- `get_request_id`
- `JsonLogFormatter`
- `ObservabilityError`
- `DuplicateHealthCheckError`
- `InvalidHealthCheckError`
