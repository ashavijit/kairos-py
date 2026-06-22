from __future__ import annotations

from time import perf_counter

from kairos import Module
from kairos.http import Controller, Get, create_asgi_app


@Controller("/health")
class HealthController:
    @Get()
    def check(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(controllers=[HealthController])
class AppModule:
    pass


def run(iterations: int = 500) -> float:
    started_at = perf_counter()
    for _ in range(iterations):
        create_asgi_app(AppModule)
    elapsed = perf_counter() - started_at
    return (elapsed / iterations) * 1_000


if __name__ == "__main__":
    print(f"{run():.3f} ms cold start")
