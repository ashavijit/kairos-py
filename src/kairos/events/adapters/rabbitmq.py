from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RabbitMQAdapter:
    """RabbitMQ adapter descriptor.

    Version: 0.1.0.
    """

    url: str
    exchange: str
