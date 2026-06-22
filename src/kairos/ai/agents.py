from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class AgentRequest:
    """Agent request.

    Version: 0.1.0.
    """

    prompt: str
    context: dict[str, object] | None = None


@dataclass(frozen=True, slots=True)
class AgentResponse:
    """Agent response.

    Version: 0.1.0.
    """

    content: str
    metadata: dict[str, object] | None = None


class Agent(Protocol):
    """Agent protocol.

    Version: 0.1.0.
    """

    def run(self, request: AgentRequest) -> AgentResponse:
        """Run an agent request.

        Version: 0.1.0.
        """
        ...
