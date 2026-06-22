from __future__ import annotations

import sys
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PythonCompatibility:
    """Python runtime compatibility report.

    Version: 0.1.0.
    """

    major: int
    minor: int
    micro: int
    supported: bool

    @property
    def version(self) -> str:
        """Return the runtime version string.

        Version: 0.1.0.
        """

        return f"{self.major}.{self.minor}.{self.micro}"


def detect_python_compatibility() -> PythonCompatibility:
    """Detect whether the current Python runtime is supported.

    Version: 0.1.0.
    """

    version = sys.version_info
    return PythonCompatibility(
        major=version.major,
        minor=version.minor,
        micro=version.micro,
        supported=(version.major, version.minor) >= (3, 12),
    )
