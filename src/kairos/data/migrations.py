from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Migration:
    """Database migration definition.

    Version: 0.1.0.
    """

    id: str
    up: Callable[[], object]
    down: Callable[[], object] | None = None


@dataclass(frozen=True, slots=True)
class MigrationPlan:
    """Migration execution plan result.

    Version: 0.1.0.
    """

    applied: tuple[str, ...]
    skipped: tuple[str, ...]


def apply_migrations(
    migrations: tuple[Migration, ...],
    *,
    already_applied: tuple[str, ...] = (),
) -> MigrationPlan:
    """Apply unapplied migrations in declaration order.

    Version: 0.1.0.
    """

    applied_ids = set(already_applied)
    applied: list[str] = []
    skipped: list[str] = []
    for migration in migrations:
        if migration.id in applied_ids:
            skipped.append(migration.id)
            continue
        migration.up()
        applied.append(migration.id)
        applied_ids.add(migration.id)
    return MigrationPlan(applied=tuple(applied), skipped=tuple(skipped))
