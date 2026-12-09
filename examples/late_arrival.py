from datetime import datetime, timezone

from magi_evidence import EvidenceRecord, visible_at


def t(hour: int, minute: int) -> datetime:
    return datetime(2026, 12, 9, hour, minute, tzinfo=timezone.utc)


record = EvidenceRecord(
    event_time=t(11, 55),
    acquired_at=t(12, 8),
    payload={"message": "Evidence about an earlier event"},
)

decision_time = t(12, 0)

print("event happened by decision:", record.event_time <= decision_time)
print("evidence actually available:", visible_at(record, decision_time))
