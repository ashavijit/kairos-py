from __future__ import annotations

from kairos import __version__
from kairos.core import RuntimeEnvironment, detect_runtime


def doctor_report(runtime: RuntimeEnvironment | None = None) -> str:
    """Return a local Kairos development environment report.

    Version: 0.1.0.
    """

    environment = runtime or detect_runtime()
    return "\n".join(
        (
            f"Kairos {__version__}",
            f"Python {environment.python_version}",
            f"Runtime {environment.implementation}",
            f"AsyncIO {environment.asyncio_policy}",
            "Status OK",
        )
    )
