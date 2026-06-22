from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from kairos.config.errors import InvalidConfigError


class ConfigSource(Protocol):
    """Configuration source contract.

    Version: 0.1.0.
    """

    def load(self) -> Mapping[str, str]:
        """Load configuration values.

        Version: 0.1.0.
        """
        ...


@dataclass(frozen=True, slots=True)
class MappingConfigSource:
    """Configuration source backed by a mapping.

    Version: 0.1.0.
    """

    values: Mapping[str, str]

    def load(self) -> Mapping[str, str]:
        """Load configuration values.

        Version: 0.1.0.
        """

        return self.values


@dataclass(frozen=True, slots=True)
class EnvironmentConfigSource:
    """Configuration source backed by process environment variables.

    Version: 0.1.0.
    """

    prefix: str | None = None
    strip_prefix: bool = False

    def load(self) -> Mapping[str, str]:
        """Load configuration values.

        Version: 0.1.0.
        """

        if self.prefix is None:
            return dict(os.environ)
        values: dict[str, str] = {}
        for key, value in os.environ.items():
            if not key.startswith(self.prefix):
                continue
            output_key = key.removeprefix(self.prefix) if self.strip_prefix else key
            values[output_key] = value
        return values


@dataclass(frozen=True, slots=True)
class DotEnvConfigSource:
    """Configuration source backed by a .env-style file.

    Version: 0.1.0.
    """

    path: Path
    required: bool = True

    def load(self) -> Mapping[str, str]:
        """Load configuration values.

        Version: 0.1.0.
        """

        if not self.path.exists():
            if self.required:
                raise InvalidConfigError(f"Configuration file {self.path} does not exist.")
            return {}
        values: dict[str, str] = {}
        for line_number, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
            parsed = _parse_dotenv_line(line, line_number=line_number, path=self.path)
            if parsed is not None:
                key, value = parsed
                values[key] = value
        return values


type ConfigSourceInput = Mapping[str, str] | ConfigSource


def load_config_sources(*sources: ConfigSourceInput) -> tuple[Mapping[str, str], ...]:
    """Load configuration source inputs into mappings.

    Version: 0.1.0.
    """

    loaded: list[Mapping[str, str]] = []
    for source in sources:
        if isinstance(source, Mapping):
            loaded.append(source)
            continue
        loaded.append(source.load())
    return tuple(loaded)


def _parse_dotenv_line(
    line: str,
    *,
    line_number: int,
    path: Path,
) -> tuple[str, str] | None:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None
    if "=" not in stripped:
        raise InvalidConfigError(
            f"Invalid configuration line {line_number} in {path}: expected KEY=VALUE."
        )
    key, value = stripped.split("=", 1)
    key = key.strip()
    if not key:
        raise InvalidConfigError(
            f"Invalid configuration line {line_number} in {path}: key cannot be empty."
        )
    return key, _strip_quotes(value.strip())


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value
