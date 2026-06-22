# Events, Scheduler, And Cache

Public API version: `0.1.0`.

These APIs provide in-process foundations for application workflows.

## Events

```python
import asyncio

from kairos.events import EventBus, event_handler, get_event_handler_definition


class OrderCreated:
    def __init__(self, order_id: str) -> None:
        self.order_id = order_id


@event_handler(OrderCreated)
def handle_order_created(event: object) -> str:
    if isinstance(event, OrderCreated):
        return event.order_id
    return "ignored"


bus = EventBus()
bus.subscribe(OrderCreated, handle_order_created)

results = asyncio.run(bus.publish(OrderCreated("order-1")))
definition = get_event_handler_definition(handle_order_created)
```

## Scheduler

```python
import asyncio
from datetime import datetime

from kairos.scheduler import CronExpression, InMemoryLockRegistry, RetryPolicy, retry_async


cron = CronExpression(minute="0", hour="2")
matches = cron.matches(datetime(2026, 1, 1, 2, 0))

locks = InMemoryLockRegistry()
if locks.acquire("nightly"):
    locks.release("nightly")

result = asyncio.run(retry_async(lambda: "ok", RetryPolicy(attempts=3)))
```

## Cache

```python
from kairos.cache import CachePolicy, MemoryCacheStore, cached


store = MemoryCacheStore()


@cached(store, policy=CachePolicy(ttl_seconds=60), namespace="orders")
def count_orders() -> int:
    return 42


assert count_orders() == 42
```

## Public API

- `EventBus`
- `EventHandler`
- `HandlesEvent`
- `EventHandlerDefinition`
- `event_handler`
- `get_event_handler_definition`
- `KafkaAdapter`
- `NatsAdapter`
- `RabbitMQAdapter`
- `ScheduledJob`
- `JobRegistry`
- `JobCallable`
- `CronExpression`
- `InMemoryLockRegistry`
- `RetryPolicy`
- `retry_async`
- `CacheKeyBuilder`
- `CachePolicy`
- `CacheEntry`
- `MemoryCacheStore`
- `cached`
