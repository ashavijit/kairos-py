from __future__ import annotations

import json
import logging


class JsonLogFormatter(logging.Formatter):
    """JSON formatter for structured application logs.

    Version: 0.1.0.
    """

    def format(self, record: logging.LogRecord) -> str:
        """Format a log record as compact JSON.

        Version: 0.1.0.
        """

        payload: dict[str, object] = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "time": self.formatTime(record, self.datefmt),
        }
        if record.exc_info is not None:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, separators=(",", ":"), default=str)
