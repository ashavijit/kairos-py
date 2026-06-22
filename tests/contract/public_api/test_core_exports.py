from kairos import (
    ApplicationDiagnostics,
    RuntimeEnvironment,
    bootstrap_application,
    describe_application,
    detect_runtime,
)
from kairos.core import (
    KairosApplication,
    call_lifecycle_hook,
    run_lifecycle_hook,
)


def test_core_public_exports_are_available() -> None:
    assert ApplicationDiagnostics is not None
    assert RuntimeEnvironment is not None
    assert KairosApplication is not None
    assert bootstrap_application is not None
    assert describe_application is not None
    assert detect_runtime is not None
    assert call_lifecycle_hook is not None
    assert run_lifecycle_hook is not None
