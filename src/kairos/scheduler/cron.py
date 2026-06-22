from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class CronExpression:
    """Small cron expression matcher for minute and hour fields.

    Version: 0.1.0.
    """

    minute: str = "*"
    hour: str = "*"

    def matches(self, value: datetime) -> bool:
        """Return whether a datetime matches the expression.

        Version: 0.1.0.
        """

        return _matches_field(self.minute, value.minute) and _matches_field(self.hour, value.hour)


def _matches_field(field: str, value: int) -> bool:
    return field == "*" or field == str(value)
