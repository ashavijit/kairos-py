from __future__ import annotations


class CacheKeyBuilder:
    """Cache key builder.

    Version: 0.1.0.
    """

    def __init__(self, namespace: str = "kairos") -> None:
        """Create a cache key builder.

        Version: 0.1.0.
        """

        self._namespace = namespace

    def build(self, *parts: object) -> str:
        """Build a cache key from parts.

        Version: 0.1.0.
        """

        escaped = [str(part).replace(":", "_") for part in parts]
        return ":".join((self._namespace, *escaped))
