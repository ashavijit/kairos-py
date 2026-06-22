"""Plugins public API.

Version: 0.1.0.
"""

from kairos.plugins.discovery import load_plugin_manifest
from kairos.plugins.extension_points import ExtensionPoint, ExtensionRegistry
from kairos.plugins.lifecycle import start_plugins, stop_plugins
from kairos.plugins.manifest import PluginManifest
from kairos.plugins.registry import PluginRegistry

__all__ = [
    "ExtensionPoint",
    "ExtensionRegistry",
    "PluginManifest",
    "PluginRegistry",
    "load_plugin_manifest",
    "start_plugins",
    "stop_plugins",
]
