from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NatsAdapter:
    """NATS adapter descriptor.

    Version: 0.1.0.
    """

    url: str
    subject: str
