from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from kairos.config.errors import InvalidConfigError
from kairos.config.loader import Config, load_config
from kairos.config.schema import ConfigSchema


@dataclass(frozen=True, slots=True)
class ConfigProfile:
    """Named configuration profile.

    Version: 0.1.0.
    """

    name: str
    values: Mapping[str, str]


@dataclass(frozen=True, slots=True)
class ConfigProfiles:
    """Configuration profile collection.

    Version: 0.1.0.
    """

    base: Mapping[str, str] = field(default_factory=lambda: {})
    profiles: tuple[ConfigProfile, ...] = ()

    def activate(self, name: str) -> Mapping[str, str]:
        """Return base values merged with one active profile.

        Version: 0.1.0.
        """

        for profile in self.profiles:
            if profile.name == name:
                return {**self.base, **profile.values}
        raise InvalidConfigError(f"Configuration profile {name!r} is not registered.")


def load_profiled_config(
    profiles: ConfigProfiles,
    active_profile: str,
    *,
    schema: ConfigSchema | None = None,
) -> Config:
    """Load configuration for one active profile.

    Version: 0.1.0.
    """

    return load_config(profiles.activate(active_profile), schema=schema)
