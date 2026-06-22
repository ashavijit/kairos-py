from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from kairos.di import Container


@dataclass(frozen=True, slots=True)
class Settings:
    name: str = "kairos"


class Repository:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings


class Service:
    def __init__(self, repository: Repository) -> None:
        self.repository = repository


def run(iterations: int = 200_000) -> float:
    container = Container()
    container.register(Settings)
    container.register(Repository)
    container.register(Service)
    container.initialize_singletons()

    started_at = perf_counter()
    for _ in range(iterations):
        container.resolve(Service, Service)
    elapsed = perf_counter() - started_at
    return iterations / elapsed


if __name__ == "__main__":
    print(f"{run():.0f} DI resolutions/second")
