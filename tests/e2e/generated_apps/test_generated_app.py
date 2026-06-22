import sys
from importlib import import_module
from pathlib import Path
from typing import cast

from kairos.cli.commands.new import create_project
from kairos.http import KairosASGIApp
from kairos.testing import HTTPTestClient


def test_generated_app_serves_health_route(tmp_path: Path) -> None:
    project_path = tmp_path / "orders-api"
    create_project(project_path)
    source_path = str(project_path / "src")
    sys.path.insert(0, source_path)
    try:
        app_module = import_module("orders_api.app")
        app = cast(object, app_module.__dict__["app"])
    finally:
        sys.path.remove(source_path)

    assert isinstance(app, KairosASGIApp)
    response = HTTPTestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
