import asyncio

from kairos.events import EventBus, event_handler, get_event_handler_definition


class UserCreated:
    def __init__(self, user_id: str) -> None:
        self.user_id = user_id


def test_event_bus_publishes_to_sync_and_async_handlers() -> None:
    bus = EventBus()
    events: list[str] = []

    def sync_handler(event: object) -> None:
        if isinstance(event, UserCreated):
            events.append(f"sync:{event.user_id}")

    async def async_handler(event: object) -> str:
        if isinstance(event, UserCreated):
            events.append(f"async:{event.user_id}")
        return "done"

    bus.subscribe(UserCreated, sync_handler)
    bus.subscribe(UserCreated, async_handler)

    results = asyncio.run(bus.publish(UserCreated("1")))

    assert events == ["sync:1", "async:1"]
    assert results == (None, "done")


def test_event_handler_decorator_attaches_metadata() -> None:
    @event_handler(UserCreated)
    def handle(event: object) -> None:
        return None

    definition = get_event_handler_definition(handle)

    assert definition is not None
    assert definition.event_type is UserCreated
