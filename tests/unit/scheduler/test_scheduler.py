import asyncio
from datetime import datetime

import pytest

from kairos.scheduler import (
    CronExpression,
    InMemoryLockRegistry,
    JobRegistry,
    RetryPolicy,
    ScheduledJob,
    retry_async,
)


def test_job_registry_registers_jobs() -> None:
    registry = JobRegistry()
    job = ScheduledJob("nightly", lambda: "done")

    registry.register(job)

    assert registry.get("nightly") == job


def test_cron_expression_matches_minute_and_hour() -> None:
    expression = CronExpression(minute="30", hour="2")

    assert expression.matches(datetime(2026, 1, 1, 2, 30))
    assert not expression.matches(datetime(2026, 1, 1, 3, 30))


def test_lock_registry_acquires_and_releases_locks() -> None:
    locks = InMemoryLockRegistry()

    assert locks.acquire("job")
    assert not locks.acquire("job")
    locks.release("job")
    assert locks.acquire("job")


def test_retry_async_retries_until_success() -> None:
    attempts = 0

    async def operation() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 2:
            raise RuntimeError("try again")
        return "ok"

    result = asyncio.run(retry_async(operation, RetryPolicy(attempts=3)))

    assert result == "ok"
    assert attempts == 2


def test_retry_async_raises_last_error() -> None:
    async def operation() -> str:
        raise RuntimeError("offline")

    with pytest.raises(RuntimeError, match="offline"):
        asyncio.run(retry_async(operation))
