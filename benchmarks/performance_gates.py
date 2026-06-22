from __future__ import annotations

import sys
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

asgi_app = import_module("benchmarks.asgi_app")
cold_start = import_module("benchmarks.cold_start")
di_resolution = import_module("benchmarks.di_resolution")
http_router = import_module("benchmarks.http_router")
middleware_overhead = import_module("benchmarks.middleware_overhead")

MIN_ROUTER_MATCHES_PER_SECOND = 100_000
MIN_ASGI_REQUESTS_PER_SECOND = 100_000
MIN_MIDDLEWARE_REQUESTS_PER_SECOND = 100_000
MIN_DI_RESOLUTIONS_PER_SECOND = 100_000
MAX_COLD_START_MS = 25.0


@dataclass(frozen=True, slots=True)
class PerformanceGateResult:
    name: str
    value: float
    threshold: float
    unit: str
    passed: bool

    def line(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        return f"{status} {self.name}: {self.value:.0f} {self.unit} threshold={self.threshold:.0f}"


def collect_results() -> tuple[PerformanceGateResult, ...]:
    router_rate = http_router.run(iterations=100_000)
    asgi_rate = asgi_app.run(iterations=50_000)
    middleware_rate = middleware_overhead.run(iterations=25_000)
    di_rate = di_resolution.run(iterations=200_000)
    cold_start_ms = cold_start.run(iterations=500)

    return (
        _minimum_gate(
            "radix_router",
            router_rate,
            MIN_ROUTER_MATCHES_PER_SECOND,
            "matches/second",
        ),
        _minimum_gate(
            "asgi_app",
            asgi_rate,
            MIN_ASGI_REQUESTS_PER_SECOND,
            "requests/second",
        ),
        _minimum_gate(
            "middleware_stack",
            middleware_rate,
            MIN_MIDDLEWARE_REQUESTS_PER_SECOND,
            "requests/second",
        ),
        _minimum_gate(
            "di_resolution",
            di_rate,
            MIN_DI_RESOLUTIONS_PER_SECOND,
            "resolutions/second",
        ),
        PerformanceGateResult(
            name="cold_start",
            value=cold_start_ms,
            threshold=MAX_COLD_START_MS,
            unit="ms",
            passed=cold_start_ms <= MAX_COLD_START_MS,
        ),
    )


def assert_performance_gates() -> tuple[PerformanceGateResult, ...]:
    results = collect_results()
    failures = tuple(result for result in results if not result.passed)
    if failures:
        detail = "\n".join(result.line() for result in results)
        raise AssertionError(f"Performance gates failed:\n{detail}")
    return results


def main() -> None:
    results = assert_performance_gates()
    for result in results:
        print(result.line())


def _minimum_gate(
    name: str,
    value: float,
    threshold: float,
    unit: str,
) -> PerformanceGateResult:
    return PerformanceGateResult(
        name=name,
        value=value,
        threshold=threshold,
        unit=unit,
        passed=value >= threshold,
    )


if __name__ == "__main__":
    main()
