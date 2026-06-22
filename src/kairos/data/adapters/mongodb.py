from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MongoDBAdapter:
    """MongoDB adapter descriptor.

    Version: 0.1.0.
    """

    uri: str
    database: str

    @property
    def name(self) -> str:
        """Return the adapter name.

        Version: 0.1.0.
        """

        return "mongodb"
