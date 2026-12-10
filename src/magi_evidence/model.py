from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class EvidenceRecord:
    """A minimal evidence record for decision-time replay experiments."""

    event_time: datetime
    acquired_at: datetime
    payload: Any

    def __post_init__(self) -> None:
        if self.event_time.utcoffset() is None or self.acquired_at.utcoffset() is None:
            raise ValueError("event_time and acquired_at must be timezone-aware")


def visible_at(record: EvidenceRecord, decision_time: datetime) -> bool:
    """Return whether the evidence had been acquired by decision_time."""

    if decision_time.utcoffset() is None:
        raise ValueError("decision_time must be timezone-aware")

    return record.acquired_at.astimezone(timezone.utc) <= decision_time.astimezone(timezone.utc)
