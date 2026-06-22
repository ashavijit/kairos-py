from __future__ import annotations


class KairosError(Exception):
    """Base class for Kairos framework errors.

    Version: 0.1.0.
    """


class InvalidModuleError(KairosError):
    """Raised when a class is not a valid Kairos module.

    Version: 0.1.0.
    """


class DuplicateModuleError(KairosError):
    """Raised when a module graph contains an invalid duplicate.

    Version: 0.1.0.
    """


class ModuleCycleError(KairosError):
    """Raised when module imports contain a cycle.

    Version: 0.1.0.
    """
