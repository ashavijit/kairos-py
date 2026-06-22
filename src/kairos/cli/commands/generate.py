from __future__ import annotations

from pathlib import Path

SUPPORTED_ARTIFACTS = ("module", "provider", "controller")


def generate_artifact(kind: str, name: str, path: Path) -> Path:
    """Generate a Kairos source artifact.

    Version: 0.1.0.
    """

    normalized_kind = kind.lower()
    if normalized_kind not in SUPPORTED_ARTIFACTS:
        expected = ", ".join(SUPPORTED_ARTIFACTS)
        raise ValueError(f"Unsupported artifact kind {kind!r}. Expected one of: {expected}.")
    path.mkdir(parents=True, exist_ok=True)
    file_path = path / f"{_snake_case(name)}.py"
    file_path.write_text(
        _artifact_template(normalized_kind, name),
        encoding="utf-8",
    )
    return file_path


def _artifact_template(kind: str, name: str) -> str:
    class_stem = _pascal_case(name)
    if kind == "module":
        return f"""from kairos import Module


@Module()
class {class_stem}Module:
    pass
"""
    if kind == "provider":
        return f"""class {class_stem}Provider:
    pass
"""
    prefix = _route_prefix(name)
    return f"""from kairos.http import Controller, Get


@Controller("/{prefix}")
class {class_stem}Controller:
    @Get()
    async def list(self) -> dict[str, str]:
        return {{"status": "ok"}}
"""


def _snake_case(name: str) -> str:
    words = _words(name)
    return "_".join(word.lower() for word in words) or "artifact"


def _pascal_case(name: str) -> str:
    words = _words(name)
    return "".join(word[:1].upper() + word[1:].lower() for word in words) or "Artifact"


def _route_prefix(name: str) -> str:
    words = _words(name)
    return "-".join(word.lower() for word in words) or "artifact"


def _words(name: str) -> tuple[str, ...]:
    normalized = name.replace("-", "_").replace(" ", "_")
    return tuple(part for part in normalized.split("_") if part)
