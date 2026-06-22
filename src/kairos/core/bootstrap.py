from __future__ import annotations

from kairos.core.application import KairosApplication


def bootstrap_application(root_module: type[object]) -> KairosApplication:
    """Bootstrap a Kairos application from a root module.

    Version: 0.1.0.
    """

    return KairosApplication.create(root_module)
