import json
import logging

from kairos.observability import JsonLogFormatter


def test_json_log_formatter_outputs_compact_json() -> None:
    record = logging.LogRecord(
        name="kairos.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="hello %s",
        args=("world",),
        exc_info=None,
    )

    payload = json.loads(JsonLogFormatter().format(record))

    assert payload["level"] == "INFO"
    assert payload["logger"] == "kairos.test"
    assert payload["message"] == "hello world"
    assert "time" in payload
