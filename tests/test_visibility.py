from datetime import datetime, timezone

import unittest

from magi_evidence import EvidenceRecord, visible_at


def utc(hour: int, minute: int) -> datetime:
    return datetime(2026, 12, 9, hour, minute, tzinfo=timezone.utc)


class VisibilityTests(unittest.TestCase):
    def test_event_can_precede_decision_while_evidence_is_still_unavailable(self) -> None:
        record = EvidenceRecord(
            event_time=utc(12, 0),
            acquired_at=utc(12, 8),
            payload={"claim": "example"},
        )

        assert visible_at(record, utc(12, 5)) is False
        assert visible_at(record, utc(12, 8)) is True


    def test_event_time_alone_would_leak_later_acquired_evidence(self) -> None:
        record = EvidenceRecord(
            event_time=utc(11, 55),
            acquired_at=utc(12, 8),
            payload={"claim": "late evidence"},
        )

        decision_time = utc(12, 0)

        timestamp_only_would_include = record.event_time <= decision_time
        acquisition_aware_would_include = visible_at(record, decision_time)

        assert timestamp_only_would_include is True
        assert acquisition_aware_would_include is False


    def test_naive_datetimes_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            EvidenceRecord(
                event_time=datetime(2026, 12, 9, 12, 0),
                acquired_at=utc(12, 8),
                payload={},
            )
