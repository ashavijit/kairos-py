"""Core public API.

Version: 0.1.0.
"""

from kairos.core.application import KairosApplication
from kairos.core.bootstrap import bootstrap_application
from kairos.core.diagnostics import ApplicationDiagnostics, describe_application
from kairos.core.lifecycle import call_lifecycle_hook, run_lifecycle_hook
from kairos.core.runtime import RuntimeEnvironment, detect_runtime

__all__ = [
    "ApplicationDiagnostics",
    "KairosApplication",
    "RuntimeEnvironment",
    "bootstrap_application",
    "call_lifecycle_hook",
    "describe_application",
    "detect_runtime",
    "run_lifecycle_hook",
]
