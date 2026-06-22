# Plugins And AI

Public API version: `0.1.0`.

Plugins and AI APIs define extension contracts. They do not impose external services.

## Plugins

```python
from kairos.plugins import ExtensionPoint, ExtensionRegistry, PluginManifest, PluginRegistry


plugins = PluginRegistry()
plugins.register(PluginManifest("audit", "0.1.0", "audit:Plugin"))

point = ExtensionPoint("audit.sink", "AuditSink")
extensions = ExtensionRegistry()
extensions.register(point, object())

assert plugins.get("audit") is not None
```

## Plugin Manifest Files

```json
{
  "name": "audit",
  "version": "0.1.0",
  "entrypoint": "audit:Plugin",
  "capabilities": ["audit"]
}
```

```python
from pathlib import Path

from kairos.plugins import load_plugin_manifest


manifest = load_plugin_manifest(Path("plugin.json"))
```

## AI Helpers

```python
from kairos.ai import AgentRequest, AgentResponse, MCPRegistry, MCPTool, render_module_code


request = AgentRequest("Generate an orders module")
response = AgentResponse("done")

registry = MCPRegistry()
registry.register(MCPTool("search", "Search project context"))

source = render_module_code("orders")
```

## Public API

- `PluginManifest`
- `PluginRegistry`
- `ExtensionPoint`
- `ExtensionRegistry`
- `load_plugin_manifest`
- `start_plugins`
- `stop_plugins`
- `Agent`
- `AgentRequest`
- `AgentResponse`
- `CodegenRequest`
- `render_module_code`
- `render_api_doc`
- `MCPTool`
- `MCPRegistry`
