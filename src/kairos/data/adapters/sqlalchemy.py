from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SqlAlchemyAdapter:
    """SQLAlchemy adapter descriptor.

    Version: 0.1.0.
    """

    database_url: str

    @property
    def name(self) -> str:
        """Return the adapter name.

        Version: 0.1.0.
        """

        return "sqlalchemy"
