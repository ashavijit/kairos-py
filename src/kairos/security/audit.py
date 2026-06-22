from __future__ import annotations

from dataclasses import dataclass, field
from time import time


@dataclass(frozen=True, slots=True)
class AuditEvent:
    """Security audit event.

    Version: 0.1.0.
    """

    action: str
    actor_id: str
    resource: str
    timestamp: float = field(default_factory=time)


class InMemoryAuditSink:
    """In-memory audit event sink.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty audit sink.

        Version: 0.1.0.
        """

        self._events: list[AuditEvent] = []

    def record(self, event: AuditEvent) -> None:
        """Record an audit event.

        Version: 0.1.0.
        """

        self._events.append(event)

    def events(self) -> tuple[AuditEvent, ...]:
        """Return recorded audit events.

        Version: 0.1.0.
        """

        return tuple(self._events)
