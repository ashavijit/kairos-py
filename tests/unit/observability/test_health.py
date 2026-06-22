import asyncio
from typing import cast

import pytest

from kairos.observability import (
    DuplicateHealthCheckError,
    HealthCheck,
    HealthCheckResult,
    HealthRegistry,
    HealthStatus,
    InvalidHealthCheckError,
)


def test_health_registry_runs_sync_and_async_checks_in_order() -> None:
    registry = HealthRegistry()

    def database() -> HealthCheckResult:
        return HealthCheckResult.pass_("database")

    async def cache() -> HealthCheckResult:
        return HealthCheckResult.warn("cache", {"latency_ms": 50})

    registry.register("database", database)
    registry.register("cache", cache)

    report = asyncio.run(registry.check_all())

    assert registry.names() == ("database", "cache")
    assert report.status is HealthStatus.WARN
    assert report.as_dict() == {
        "status": "warn",
        "checks": [
            {"name": "database", "status": "pass", "details": {}},
            {"name": "cache", "status": "warn", "details": {"latency_ms": 50}},
        ],
    }


def test_health_registry_aggregates_failure_status() -> None:
    registry = HealthRegistry()
    registry.register("db", lambda: HealthCheckResult.fail("db"))

    report = asyncio.run(registry.check_all())

    assert report.status is HealthStatus.FAIL


def test_health_registry_rejects_duplicate_names() -> None:
    registry = HealthRegistry()
    registry.register("db", lambda: HealthCheckResult.pass_("db"))

    with pytest.raises(DuplicateHealthCheckError, match="already registered"):
        registry.register("db", lambda: HealthCheckResult.pass_("db"))


def test_health_registry_rejects_invalid_results() -> None:
    registry = HealthRegistry()
    registry.register("bad", cast(HealthCheck, lambda: "ok"))

    with pytest.raises(InvalidHealthCheckError, match="HealthCheckResult"):
        asyncio.run(registry.check("bad"))
