from __future__ import annotations

from kairos.di import ProviderDefinition, provide


def override_value(token: object, value: object) -> ProviderDefinition:
    """Create a provider override for a fixed value.

    Version: 0.1.0.
    """

    return provide(token, use_value=value)
