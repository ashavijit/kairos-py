from pathlib import Path

import pytest

from kairos.config import (
    ConfigProfile,
    ConfigProfiles,
    DotEnvConfigSource,
    EnvironmentConfigSource,
    InvalidConfigError,
    MappingConfigSource,
    is_secret_key,
    load_config,
    load_profiled_config,
    redact_mapping,
)


def test_load_config_accepts_mapping_and_source_objects(tmp_path: Path) -> None:
    dotenv = tmp_path / ".env"
    dotenv.write_text(
        """
APP_ENV=local
PORT="8000"
# ignored
""",
        encoding="utf-8",
    )

    config = load_config(
        MappingConfigSource({"APP_ENV": "base"}),
        DotEnvConfigSource(dotenv),
        {"PORT": "9000"},
    )

    assert config.require("APP_ENV") == "local"
    assert config.get_int("PORT") == 9000


def test_dotenv_source_rejects_invalid_lines(tmp_path: Path) -> None:
    dotenv = tmp_path / ".env"
    dotenv.write_text("BROKEN\n", encoding="utf-8")

    with pytest.raises(InvalidConfigError, match="expected KEY=VALUE"):
        DotEnvConfigSource(dotenv).load()


def test_environment_source_filters_prefix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KAIROS_PORT", "8000")
    monkeypatch.setenv("OTHER_PORT", "9000")

    values = EnvironmentConfigSource(prefix="KAIROS_", strip_prefix=True).load()

    assert values == {"PORT": "8000"}


def test_profiled_config_merges_base_and_active_profile() -> None:
    profiles = ConfigProfiles(
        base={"APP_ENV": "base", "PORT": "8000"},
        profiles=(ConfigProfile("prod", {"APP_ENV": "prod"}),),
    )

    config = load_profiled_config(profiles, "prod")

    assert config.require("APP_ENV") == "prod"
    assert config.get_int("PORT") == 8000


def test_secret_helpers_redact_sensitive_values() -> None:
    assert is_secret_key("DATABASE_PASSWORD")
    assert redact_mapping({"DATABASE_PASSWORD": "secret", "APP_ENV": "dev"}) == {
        "APP_ENV": "dev",
        "DATABASE_PASSWORD": "***",
    }
