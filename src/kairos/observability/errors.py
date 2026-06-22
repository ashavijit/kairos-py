from __future__ import annotations

from kairos.core.errors import KairosError


class ObservabilityError(KairosError):
    """Base class for observability errors.

    Version: 0.1.0.
    """


class DuplicateHealthCheckError(ObservabilityError):
    """Raised when a health check name is registered more than once.

    Version: 0.1.0.
    """


class InvalidHealthCheckError(ObservabilityError):
    """Raised when a health check returns an invalid value.

    Version: 0.1.0.
    """
