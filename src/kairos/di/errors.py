from __future__ import annotations

from kairos.core.errors import KairosError


class DependencyInjectionError(KairosError):
    """Base class for dependency injection errors.

    Version: 0.1.0.
    """


class ProviderConfigurationError(DependencyInjectionError):
    """Raised when a provider declaration is invalid.

    Version: 0.1.0.
    """


class DuplicateProviderError(DependencyInjectionError):
    """Raised when a token is registered more than once.

    Version: 0.1.0.
    """


class MissingProviderError(DependencyInjectionError):
    """Raised when a provider token cannot be resolved.

    Version: 0.1.0.
    """


class CircularDependencyError(DependencyInjectionError):
    """Raised when provider dependencies contain a cycle.

    Version: 0.1.0.
    """
