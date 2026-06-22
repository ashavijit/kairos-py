from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

from kairos.core._metadata import get_metadata, set_metadata
from kairos.events.handlers import EventHandler

T = TypeVar("T", bound=EventHandler)


@dataclass(frozen=True, slots=True)
class EventHandlerDefinition:
    """Event handler metadata.

    Version: 0.1.0.
    """

    event_type: type[object]


def event_handler(event_type: type[object]) -> Callable[[T], T]:
    """Declare a callable as an event handler.

    Version: 0.1.0.
    """

    def decorate(handler: T) -> T:
        set_metadata(handler, "__kairos_event_handler__", EventHandlerDefinition(event_type))
        return handler

    return decorate


def get_event_handler_definition(handler: object) -> EventHandlerDefinition | None:
    """Return event handler metadata when present.

    Version: 0.1.0.
    """

    definition = get_metadata(handler, "__kairos_event_handler__")
    return definition if isinstance(definition, EventHandlerDefinition) else None
