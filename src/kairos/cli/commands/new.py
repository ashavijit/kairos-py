from __future__ import annotations

from pathlib import Path


def create_project(path: Path, name: str | None = None) -> None:
    """Create a minimal Kairos application project.

    Version: 0.1.0.
    """

    project_name = name or _normalize_project_name(path.name)
    package_name = project_name.replace("-", "_")
    package_root = path / "src" / package_name
    package_root.mkdir(parents=True, exist_ok=True)
    (package_root / "__init__.py").write_text("", encoding="utf-8")
    (package_root / "app.py").write_text(_app_template(), encoding="utf-8")
    (path / "pyproject.toml").write_text(
        _pyproject_template(project_name, package_name),
        encoding="utf-8",
    )
    (path / "README.md").write_text(f"# {project_name}\n", encoding="utf-8")


def _normalize_project_name(name: str) -> str:
    normalized = name.strip().lower().replace("_", "-")
    return normalized or "kairos-app"


def _app_template() -> str:
    return """from kairos import Module
from kairos.http import Controller, Get, create_asgi_app


@Controller("/health")
class HealthController:
    @Get()
    async def check(self) -> dict[str, str]:
        return {"status": "ok"}


@Module(controllers=[HealthController])
class AppModule:
    pass


app = create_asgi_app(AppModule)
"""


def _pyproject_template(project_name: str, package_name: str) -> str:
    return f'''[project]
name = "{project_name}"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["kairos"]

[tool.pytest.ini_options]
pythonpath = ["src"]

[tool.hatch.build.targets.wheel]
packages = ["src/{package_name}"]
'''
