from __future__ import annotations

import inspect
from collections import defaultdict

from kairos.events.handlers import EventHandler


class EventBus:
    """In-process event bus.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty event bus.

        Version: 0.1.0.
        """

        self._handlers: dict[type[object], list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_type: type[object], handler: EventHandler) -> None:
        """Subscribe a handler to an event type.

        Version: 0.1.0.
        """

        self._handlers[event_type].append(handler)

    async def publish(self, event: object) -> tuple[object, ...]:
        """Publish an event to matching handlers.

        Version: 0.1.0.
        """

        results: list[object] = []
        for event_type, handlers in self._handlers.items():
            if not isinstance(event, event_type):
                continue
            for handler in handlers:
                result = handler(event)
                if inspect.isawaitable(result):
                    result = await result
                results.append(result)
        return tuple(results)
