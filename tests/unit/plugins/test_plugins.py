import asyncio
import json
from pathlib import Path

from kairos.plugins import (
    ExtensionPoint,
    ExtensionRegistry,
    PluginManifest,
    PluginRegistry,
    load_plugin_manifest,
    start_plugins,
    stop_plugins,
)


def test_plugin_registry_and_extension_registry() -> None:
    manifest = PluginManifest("audit", "0.1.0", "audit:Plugin")
    plugins = PluginRegistry()
    point = ExtensionPoint("audit.sink", "AuditSink")
    extensions = ExtensionRegistry()

    plugins.register(manifest)
    extensions.register(point, "sink")

    assert plugins.get("audit") == manifest
    assert extensions.implementations(point) == ("sink",)


def test_load_plugin_manifest(tmp_path: Path) -> None:
    path = tmp_path / "plugin.json"
    path.write_text(
        json.dumps(
            {
                "name": "audit",
                "version": "0.1.0",
                "entrypoint": "audit:Plugin",
                "capabilities": ["audit"],
            }
        ),
        encoding="utf-8",
    )

    manifest = load_plugin_manifest(path)

    assert manifest.name == "audit"
    assert manifest.capabilities == ("audit",)


def test_plugin_lifecycle_runs_hooks() -> None:
    events: list[str] = []

    class Plugin:
        async def on_startup(self) -> None:
            events.append("start")

        def on_shutdown(self) -> None:
            events.append("stop")

    plugin = Plugin()

    asyncio.run(start_plugins((plugin,)))
    asyncio.run(stop_plugins((plugin,)))

    assert events == ["start", "stop"]
