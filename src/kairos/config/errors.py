from __future__ import annotations

from kairos.core.errors import KairosError


class ConfigError(KairosError):
    """Base class for configuration errors.

    Version: 0.1.0.
    """


class MissingConfigError(ConfigError):
    """Raised when required configuration is missing.

    Version: 0.1.0.
    """


class InvalidConfigError(ConfigError):
    """Raised when configuration cannot be parsed or validated.

    Version: 0.1.0.
    """
