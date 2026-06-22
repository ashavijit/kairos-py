from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from kairos.plugins.manifest import PluginManifest


def load_plugin_manifest(path: Path) -> PluginManifest:
    """Load a plugin manifest from JSON.

    Version: 0.1.0.
    """

    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Plugin manifest must be a JSON object.")
    manifest = cast(dict[object, object], payload)
    capabilities = manifest.get("capabilities", ())
    capability_values: tuple[object, ...] = (
        tuple(cast(Sequence[object], capabilities))
        if isinstance(capabilities, tuple | list)
        else ()
    )
    return PluginManifest(
        name=_required_string(manifest, "name"),
        version=_required_string(manifest, "version"),
        entrypoint=_required_string(manifest, "entrypoint"),
        capabilities=tuple(item for item in capability_values if isinstance(item, str)),
    )


def _required_string(payload: dict[object, object], key: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"Plugin manifest field {key!r} must be a non-empty string.")
    return value
