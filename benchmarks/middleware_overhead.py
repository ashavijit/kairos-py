from __future__ import annotations

import asyncio
from time import perf_counter

from kairos import Module
from kairos.http import Controller, Get, Request, Response, create_asgi_app
from kairos.http.middleware import RequestHandler
from kairos.http.types import ASGIMessage


class NoopMiddleware:
    """Minimal middleware used to measure compiled middleware overhead."""

    async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
        return await call_next(request)


@Controller("/health")
class HealthController:
    @Get()
    def check(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(
    middlewares=[NoopMiddleware, NoopMiddleware, NoopMiddleware],
    controllers=[HealthController],
)
class AppModule:
    pass


async def receive() -> ASGIMessage:
    return {"type": "http.request", "body": b"", "more_body": False}


async def send(message: ASGIMessage) -> None:
    return None


async def run_async(iterations: int) -> float:
    app = create_asgi_app(AppModule)
    scope = {"type": "http", "method": "GET", "path": "/health"}
    started_at = perf_counter()
    for _ in range(iterations):
        await app(scope, receive, send)
    elapsed = perf_counter() - started_at
    return iterations / elapsed


def run(iterations: int = 25_000) -> float:
    return asyncio.run(run_async(iterations))


if __name__ == "__main__":
    print(f"{run():.0f} middleware requests/second")
