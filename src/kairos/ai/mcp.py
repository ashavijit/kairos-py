from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MCPTool:
    """MCP tool descriptor.

    Version: 0.1.0.
    """

    name: str
    description: str


class MCPRegistry:
    """MCP tool registry.

    Version: 0.1.0.
    """

    def __init__(self) -> None:
        """Create an empty MCP registry.

        Version: 0.1.0.
        """

        self._tools: dict[str, MCPTool] = {}

    def register(self, tool: MCPTool) -> None:
        """Register an MCP tool descriptor.

        Version: 0.1.0.
        """

        self._tools[tool.name] = tool

    def get(self, name: str) -> MCPTool | None:
        """Return a registered MCP tool descriptor.

        Version: 0.1.0.
        """

        return self._tools.get(name)
