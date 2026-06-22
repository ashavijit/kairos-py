from __future__ import annotations

import tomllib
from pathlib import Path

from kairos import __version__

ROOT = Path(__file__).resolve().parents[3]


def test_packaging_metadata_matches_public_api_version() -> None:
    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text())
    project = metadata["project"]

    assert project["name"] == "kairos-py"
    assert project["version"] == __version__
    assert project["requires-python"] == ">=3.12"
    assert project["license"] == {"text": "Apache-2.0"}
    assert project["readme"] == "README.md"
    assert project["scripts"]["kai"] == "kairos.cli.app:main"
    assert project["scripts"]["kairos"] == "kairos.cli.app:main"
    assert project["urls"]["Changelog"].endswith("/CHANGELOG.md")


def test_release_files_exist() -> None:
    for path in (
        "LICENSE",
        "CHANGELOG.md",
        "README.md",
        "docs/release-process.md",
        ".github/workflows/ci.yml",
        ".github/workflows/release.yml",
        ".github/workflows/docs.yml",
    ):
        assert (ROOT / path).is_file()
