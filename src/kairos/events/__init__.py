"""Events public API.

Version: 0.1.0.
"""

from kairos.events.adapters import KafkaAdapter, NatsAdapter, RabbitMQAdapter
from kairos.events.bus import EventBus
from kairos.events.decorators import (
    EventHandlerDefinition,
    event_handler,
    get_event_handler_definition,
)
from kairos.events.handlers import EventHandler, HandlesEvent

__all__ = [
    "EventBus",
    "EventHandler",
    "EventHandlerDefinition",
    "HandlesEvent",
    "KafkaAdapter",
    "NatsAdapter",
    "RabbitMQAdapter",
    "event_handler",
    "get_event_handler_definition",
]
