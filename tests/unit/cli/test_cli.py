from __future__ import annotations

from pathlib import Path

import pytest

from kairos import __version__
from kairos.cli.app import create_project, doctor_report, main


def test_cli_version_outputs_package_version(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["version"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out.strip() == __version__


def test_cli_doctor_reports_status() -> None:
    report = doctor_report()

    assert f"Kairos {__version__}" in report
    assert "Status OK" in report


def test_cli_new_creates_minimal_project(tmp_path: Path) -> None:
    project_path = tmp_path / "orders-api"

    create_project(project_path)

    assert (project_path / "pyproject.toml").exists()
    assert (project_path / "src" / "orders_api" / "app.py").exists()
    assert "create_asgi_app" in (project_path / "src" / "orders_api" / "app.py").read_text(
        encoding="utf-8"
    )
