from pathlib import Path

import pytest

from kairos.cli.app import main
from kairos.cli.commands.generate import generate_artifact
from kairos.cli.commands.run import validate_asgi_import


def test_generate_artifact_creates_controller(tmp_path: Path) -> None:
    generated = generate_artifact("controller", "Order Items", tmp_path)

    assert generated == tmp_path / "order_items.py"
    contents = generated.read_text(encoding="utf-8")
    assert "class OrderItemsController" in contents
    assert '@Controller("/order-items")' in contents


def test_cli_generate_command_creates_artifact(tmp_path: Path) -> None:
    exit_code = main(["generate", "module", "Billing", "--path", str(tmp_path)])

    assert exit_code == 0
    assert "class BillingModule" in (tmp_path / "billing.py").read_text(encoding="utf-8")


def test_generate_artifact_rejects_unknown_kind(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unsupported artifact kind"):
        generate_artifact("service", "Orders", tmp_path)


def test_validate_asgi_import_resolves_existing_attribute() -> None:
    assert validate_asgi_import("kairos.cli.app:main") is main


def test_validate_asgi_import_rejects_invalid_import_path() -> None:
    with pytest.raises(RuntimeError, match="module:attribute"):
        validate_asgi_import("kairos.cli.app")
