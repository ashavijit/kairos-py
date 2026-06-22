from __future__ import annotations

from collections.abc import Callable


class InMemoryUnitOfWork:
    """In-memory unit of work for tests and local adapters.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty unit of work.

        Version: 0.1.0.
        """

        self._commit_callbacks: list[Callable[[], None]] = []
        self._rollback_callbacks: list[Callable[[], None]] = []
        self.committed = False
        self.rolled_back = False

    def on_commit(self, callback: Callable[[], None]) -> None:
        """Register a callback to run on commit.

        Version: 0.1.0.
        """

        self._commit_callbacks.append(callback)

    def on_rollback(self, callback: Callable[[], None]) -> None:
        """Register a callback to run on rollback.

        Version: 0.1.0.
        """

        self._rollback_callbacks.append(callback)

    def commit(self) -> None:
        """Commit the unit of work.

        Version: 0.1.0.
        """

        for callback in self._commit_callbacks:
            callback()
        self.committed = True

    def rollback(self) -> None:
        """Rollback the unit of work.

        Version: 0.1.0.
        """

        for callback in self._rollback_callbacks:
            callback()
        self.rolled_back = True
