from kairos.internal import (
    callable_name,
    detect_python_compatibility,
    ensure_instance,
    import_string,
    required_parameters,
)


def test_internal_helpers() -> None:
    def function(required: str, optional: str = "value") -> None:
        return None

    compatibility = detect_python_compatibility()

    assert compatibility.supported
    assert import_string("kairos.internal:callable_name") is callable_name
    assert callable_name(function).endswith("function")
    assert required_parameters(function) == ("required",)
    assert ensure_instance("value", str) == "value"
