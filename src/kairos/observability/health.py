from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from enum import Enum

from kairos.observability.errors import DuplicateHealthCheckError, InvalidHealthCheckError

_HEALTHY_VALUE = "pass"


class HealthStatus(Enum):
    """Health status for a component or application.

    Version: 0.1.0.
    """

    PASS = _HEALTHY_VALUE
    WARN = "warn"
    FAIL = "fail"


@dataclass(frozen=True, slots=True)
class HealthCheckResult:
    """Result returned by one health check.

    Version: 0.1.0.
    """

    name: str
    status: HealthStatus
    details: Mapping[str, object] = field(default_factory=lambda: {})

    @classmethod
    def pass_(cls, name: str, details: Mapping[str, object] | None = None) -> HealthCheckResult:
        """Create a passing health check result.

        Version: 0.1.0.
        """

        return cls(name=name, status=HealthStatus.PASS, details=details or {})

    @classmethod
    def warn(cls, name: str, details: Mapping[str, object] | None = None) -> HealthCheckResult:
        """Create a warning health check result.

        Version: 0.1.0.
        """

        return cls(name=name, status=HealthStatus.WARN, details=details or {})

    @classmethod
    def fail(cls, name: str, details: Mapping[str, object] | None = None) -> HealthCheckResult:
        """Create a failing health check result.

        Version: 0.1.0.
        """

        return cls(name=name, status=HealthStatus.FAIL, details=details or {})

    def as_dict(self) -> dict[str, object]:
        """Return this result as a JSON-ready dictionary.

        Version: 0.1.0.
        """

        return {
            "name": self.name,
            "status": self.status.value,
            "details": dict(self.details),
        }


type HealthCheck = Callable[[], HealthCheckResult | Awaitable[HealthCheckResult]]


@dataclass(frozen=True, slots=True)
class HealthReport:
    """Aggregated application health report.

    Version: 0.1.0.
    """

    status: HealthStatus
    checks: tuple[HealthCheckResult, ...]

    def as_dict(self) -> dict[str, object]:
        """Return this report as a JSON-ready dictionary.

        Version: 0.1.0.
        """

        return {
            "status": self.status.value,
            "checks": [check.as_dict() for check in self.checks],
        }


class HealthRegistry:
    """Registry for application health checks.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty health registry.

        Version: 0.1.0.
        """

        self._checks: dict[str, Callable[[], object]] = {}

    def register(self, name: str, check: HealthCheck) -> None:
        """Register a health check by name.

        Version: 0.1.0.
        """

        if name in self._checks:
            raise DuplicateHealthCheckError(f"Health check {name!r} is already registered.")
        self._checks[name] = check

    def names(self) -> tuple[str, ...]:
        """Return registered health check names in declaration order.

        Version: 0.1.0.
        """

        return tuple(self._checks)

    async def check(self, name: str) -> HealthCheckResult:
        """Run one registered health check.

        Version: 0.1.0.
        """

        check = self._checks.get(name)
        if check is None:
            raise InvalidHealthCheckError(f"Health check {name!r} is not registered.")
        return await _run_check(name, check)

    async def check_all(self) -> HealthReport:
        """Run all registered health checks.

        Version: 0.1.0.
        """

        results = tuple([await _run_check(name, check) for name, check in self._checks.items()])
        return HealthReport(status=_aggregate_status(results), checks=results)


async def _run_check(name: str, check: Callable[[], object]) -> HealthCheckResult:
    result: object = check()
    if inspect.isawaitable(result):
        result = await result
    if not isinstance(result, HealthCheckResult):
        raise InvalidHealthCheckError(
            f"Health check {name!r} must return HealthCheckResult, got {type(result).__name__}."
        )
    if result.name == name:
        return result
    return HealthCheckResult(name=name, status=result.status, details=result.details)


def _aggregate_status(results: tuple[HealthCheckResult, ...]) -> HealthStatus:
    if any(result.status is HealthStatus.FAIL for result in results):
        return HealthStatus.FAIL
    if any(result.status is HealthStatus.WARN for result in results):
        return HealthStatus.WARN
    return HealthStatus.PASS
