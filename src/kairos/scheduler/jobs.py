from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

type JobCallable = Callable[[], object | Awaitable[object]]


@dataclass(frozen=True, slots=True)
class ScheduledJob:
    """Scheduled job definition.

    Version: 0.1.0.
    """

    name: str
    run: JobCallable


class JobRegistry:
    """Registry for scheduled jobs.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty job registry.

        Version: 0.1.0.
        """

        self._jobs: dict[str, ScheduledJob] = {}

    def register(self, job: ScheduledJob) -> None:
        """Register a scheduled job.

        Version: 0.1.0.
        """

        if job.name in self._jobs:
            raise ValueError(f"Job {job.name!r} is already registered.")
        self._jobs[job.name] = job

    def get(self, name: str) -> ScheduledJob | None:
        """Return a job by name.

        Version: 0.1.0.
        """

        return self._jobs.get(name)
