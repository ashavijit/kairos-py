from __future__ import annotations

from time import perf_counter

from kairos.http import RadixRouter


def endpoint(**params: str) -> dict[str, str]:
    return params


def run(iterations: int = 100_000) -> float:
    router = RadixRouter()
    router.add("GET", "/health", endpoint)
    router.add("GET", "/users/{user_id}", endpoint)
    router.add("GET", "/assets/*path", endpoint)

    started_at = perf_counter()
    for index in range(iterations):
        router.match("GET", f"/users/{index}")
    elapsed = perf_counter() - started_at
    return iterations / elapsed


if __name__ == "__main__":
    print(f"{run():.0f} matches/second")
