from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from kairos.config.errors import InvalidConfigError, MissingConfigError
from kairos.config.schema import ConfigSchema, ConfigValueType
from kairos.config.secrets import redact_mapping
from kairos.config.sources import ConfigSourceInput, load_config_sources


@dataclass(frozen=True, slots=True)
class Config:
    """Immutable application configuration.

    Version: 0.1.0.
    """

    values: Mapping[str, str]

    def get(self, key: str, default: str | None = None) -> str | None:
        """Return a string configuration value.

        Version: 0.1.0.
        """

        return self.values.get(key, default)

    def require(self, key: str) -> str:
        """Return a required string configuration value.

        Version: 0.1.0.
        """

        value = self.get(key)
        if value is None:
            raise MissingConfigError(f"Missing required configuration key {key!r}.")
        return value

    def get_int(self, key: str, default: int | None = None) -> int | None:
        """Return an integer configuration value.

        Version: 0.1.0.
        """

        value = self.get(key)
        if value is None:
            return default
        try:
            return int(value)
        except ValueError as exc:
            raise InvalidConfigError(f"Configuration key {key!r} must be an integer.") from exc

    def get_bool(self, key: str, default: bool | None = None) -> bool | None:
        """Return a boolean configuration value.

        Version: 0.1.0.
        """

        value = self.get(key)
        if value is None:
            return default
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "on"}:
            return True
        if normalized in {"0", "false", "no", "off"}:
            return False
        raise InvalidConfigError(f"Configuration key {key!r} must be a boolean.")

    def redacted(self) -> dict[str, str]:
        """Return configuration values with secrets redacted.

        Version: 0.1.0.
        """

        return redact_mapping(self.values)


def load_config(
    *sources: ConfigSourceInput,
    schema: ConfigSchema | None = None,
) -> Config:
    """Load configuration from ordered sources.

    Version: 0.1.0.
    """

    values: dict[str, str] = {}
    for source in load_config_sources(*sources):
        values.update(source)
    config = Config(values=values)
    if schema is not None:
        _validate_schema(config, schema)
    return config


def _validate_schema(config: Config, schema: ConfigSchema) -> None:
    for field in schema.fields:
        raw_value = config.get(field.key)
        if raw_value is None:
            if field.default is not None:
                continue
            if field.required:
                raise MissingConfigError(f"Missing required configuration key {field.key!r}.")
            continue
        if field.value_type is ConfigValueType.INTEGER:
            config.get_int(field.key)
        if field.value_type is ConfigValueType.BOOLEAN:
            config.get_bool(field.key)
