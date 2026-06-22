from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ConfigValueType(Enum):
    """Supported configuration value type.

    Version: 0.1.0.
    """

    STRING = "string"
    INTEGER = "integer"
    BOOLEAN = "boolean"


@dataclass(frozen=True, slots=True)
class ConfigField:
    """Configuration schema field.

    Version: 0.1.0.
    """

    key: str
    value_type: ConfigValueType = ConfigValueType.STRING
    required: bool = True
    default: str | None = None


@dataclass(frozen=True, slots=True)
class ConfigSchema:
    """Configuration schema.

    Version: 0.1.0.
    """

    fields: tuple[ConfigField, ...]
