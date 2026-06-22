from __future__ import annotations


class InMemoryLockRegistry:
    """In-memory named lock registry.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty lock registry.

        Version: 0.1.0.
        """

        self._locked: set[str] = set()

    def acquire(self, name: str) -> bool:
        """Acquire a named lock.

        Version: 0.1.0.
        """

        if name in self._locked:
            return False
        self._locked.add(name)
        return True

    def release(self, name: str) -> None:
        """Release a named lock.

        Version: 0.1.0.
        """

        self._locked.discard(name)
