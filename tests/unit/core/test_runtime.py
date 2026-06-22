from kairos.core import RuntimeEnvironment, detect_runtime


def test_detect_runtime_returns_runtime_environment() -> None:
    runtime = detect_runtime()

    assert isinstance(runtime, RuntimeEnvironment)
    assert runtime.python_version
    assert runtime.implementation
    assert runtime.asyncio_policy
    assert runtime.as_dict()["python_version"] == runtime.python_version
