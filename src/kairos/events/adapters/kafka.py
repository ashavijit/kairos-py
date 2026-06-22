from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class KafkaAdapter:
    """Kafka adapter descriptor.

    Version: 0.1.0.
    """

    bootstrap_servers: str
    topic: str
