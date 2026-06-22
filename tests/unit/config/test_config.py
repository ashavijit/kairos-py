from __future__ import annotations

import pytest

from kairos import (
    Config,
    ConfigField,
    ConfigSchema,
    ConfigValueType,
    InvalidConfigError,
    MissingConfigError,
    Module,
    provide,
)
from kairos.config import load_config
from kairos.core import KairosApplication


def test_load_config_applies_source_precedence() -> None:
    config = load_config({"APP_ENV": "dev", "PORT": "8000"}, {"PORT": "9000"})

    assert config.require("APP_ENV") == "dev"
    assert config.get_int("PORT") == 9000


def test_load_config_validates_required_keys() -> None:
    schema = ConfigSchema(fields=(ConfigField("DATABASE_URL"),))

    with pytest.raises(MissingConfigError):
        load_config({}, schema=schema)


def test_load_config_validates_integer_and_boolean_fields() -> None:
    schema = ConfigSchema(
        fields=(
            ConfigField("PORT", ConfigValueType.INTEGER),
            ConfigField("DEBUG", ConfigValueType.BOOLEAN),
        )
    )

    config = load_config({"PORT": "8080", "DEBUG": "true"}, schema=schema)

    assert config.get_int("PORT") == 8080
    assert config.get_bool("DEBUG") is True


def test_config_rejects_invalid_integer() -> None:
    config = load_config({"PORT": "not-a-number"})

    with pytest.raises(InvalidConfigError):
        config.get_int("PORT")


def test_config_redacts_secret_values() -> None:
    config = load_config({"DATABASE_URL": "sqlite://", "API_KEY": "secret"})

    assert config.redacted() == {"API_KEY": "***", "DATABASE_URL": "sqlite://"}


def test_config_can_be_injected_from_module_provider() -> None:
    class Service:
        def __init__(self, config: Config) -> None:
            self.config = config

    config = load_config({"APP_ENV": "test"})

    @Module(providers=[provide(Config, use_value=config), Service])
    class AppModule:
        pass

    app = KairosApplication.create(AppModule)
    service = app.resolve(Service, Service)

    assert service.config.require("APP_ENV") == "test"
