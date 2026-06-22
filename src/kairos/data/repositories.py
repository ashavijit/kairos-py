from __future__ import annotations

from collections.abc import Callable
from typing import Protocol


class Repository[T](Protocol):
    """Repository contract for keyed entities.

    Version: 0.1.0.
    """

    def get(self, entity_id: str) -> T | None:
        """Return an entity by id.

        Version: 0.1.0.
        """
        ...

    def list(self) -> tuple[T, ...]:
        """Return all entities.

        Version: 0.1.0.
        """
        ...

    def save(self, entity_id: str, entity: T) -> None:
        """Save an entity by id.

        Version: 0.1.0.
        """
        ...

    def delete(self, entity_id: str) -> None:
        """Delete an entity by id.

        Version: 0.1.0.
        """
        ...


class InMemoryRepository[T]:
    """In-memory repository implementation.

    Version: 0.1.0.
    """

    def __init__(self, initial: dict[str, T] | None = None) -> None:
        """Create an in-memory repository.

        Version: 0.1.0.
        """

        self._entities: dict[str, T] = dict(initial or {})

    def get(self, entity_id: str) -> T | None:
        """Return an entity by id.

        Version: 0.1.0.
        """

        return self._entities.get(entity_id)

    def list(self) -> tuple[T, ...]:
        """Return all entities.

        Version: 0.1.0.
        """

        return tuple(self._entities.values())

    def save(self, entity_id: str, entity: T) -> None:
        """Save an entity by id.

        Version: 0.1.0.
        """

        self._entities[entity_id] = entity

    def delete(self, entity_id: str) -> None:
        """Delete an entity by id.

        Version: 0.1.0.
        """

        self._entities.pop(entity_id, None)


def repository_from_key[T](
    items: tuple[T, ...],
    key: Callable[[T], str],
) -> InMemoryRepository[T]:
    """Create an in-memory repository from entities and a key function.

    Version: 0.1.0.
    """

    return InMemoryRepository({key(item): item for item in items})
