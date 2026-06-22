from kairos.ai import (
    Agent,
    AgentRequest,
    AgentResponse,
    MCPRegistry,
    MCPTool,
    render_api_doc,
    render_module_code,
)


class EchoAgent:
    def run(self, request: AgentRequest) -> AgentResponse:
        return AgentResponse(content=request.prompt)


def test_agent_protocol_and_codegen_helpers() -> None:
    agent: Agent = EchoAgent()

    assert agent.run(AgentRequest("hello")).content == "hello"
    assert "class OrdersModule" in render_module_code("orders")
    assert render_api_doc("Orders", "Manage orders.") == "## Orders\n\nManage orders.\n"


def test_mcp_registry_registers_tools() -> None:
    registry = MCPRegistry()
    tool = MCPTool("search", "Search docs")

    registry.register(tool)

    assert registry.get("search") == tool
