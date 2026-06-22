from __future__ import annotations

import asyncio
import platform
import sys
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RuntimeEnvironment:
    """Detected Kairos runtime environment.

    Version: 0.1.0.
    """

    python_version: str
    implementation: str
    platform: str
    executable: str
    asyncio_policy: str

    def as_dict(self) -> dict[str, str]:
        """Return runtime information as a JSON-ready dictionary.

        Version: 0.1.0.
        """

        return {
            "python_version": self.python_version,
            "implementation": self.implementation,
            "platform": self.platform,
            "executable": self.executable,
            "asyncio_policy": self.asyncio_policy,
        }


def detect_runtime() -> RuntimeEnvironment:
    """Detect the current Python runtime environment.

    Version: 0.1.0.
    """

    version = sys.version_info
    return RuntimeEnvironment(
        python_version=f"{version.major}.{version.minor}.{version.micro}",
        implementation=platform.python_implementation(),
        platform=platform.platform(),
        executable=sys.executable,
        asyncio_policy=asyncio.Runner.__name__,
    )
