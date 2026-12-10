import json
from pathlib import Path
import subprocess
import sys
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from magi_evidence import EvidenceRecord, audit, visible_at

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "examples" / "cases.jsonl"


def cases():
    return {r["id"]: r for r in map(json.loads, CASES.read_text().splitlines())}


def run_cli(data):
    return subprocess.run(
        [sys.executable, "-m", "magi_evidence", "--check", "-"],
        input=data, text=True, capture_output=True,
    )


class AuditTests(unittest.TestCase):
    def test_protocol(self):
        expected = json.loads((CASES.parent / "expected.json").read_text())
        rows = {k: audit(v) for k, v in cases().items()}
        self.assertEqual({k: r["G"] for k, r in rows.items()}, expected)
        for rule, total in zip("ABUG", [6, 6, 6, 0]):
            self.assertEqual(sum(r[rule] != expected[k] for k, r in rows.items()), total)
        self.assertEqual({k for k, r in rows.items() if r["event_leaks"]},
                         {"mixed", "queued", "late"})
        self.assertEqual([k for k, r in rows.items() if r["acquisition_leaks"]], ["queued"])

    def test_hidden_future_does_not_change_as_of_fields(self):
        data = cases()
        before = data["late"]
        after = dict(before, records=[], coverage=data["late-coverage"]["coverage"])
        for field in ("G", "witnesses", "coverage"):
            self.assertEqual(audit(before)[field], audit(after)[field])

    def test_mixed_order(self):
        case = cases()["mixed"]
        result = audit(case)
        case["records"].reverse()
        self.assertEqual(result, audit(case))
        self.assertEqual(result["witnesses"], ["r1"])
        self.assertEqual(result["event_leaks"], ["r2"])

    def test_closed_start_and_offsets(self):
        case = cases()["on-time"]
        case["records"][0]["event_time"] = "2026-01-01T21:00:00+09:00"
        self.assertEqual(audit(case)["G"], "YES")
        case["records"][0]["event_time"] = "2026-01-01T20:59:59.999999+09:00"
        self.assertEqual(audit(case)["G"], "UNKNOWN")

    def test_repeated_hour(self):
        zone = ZoneInfo("America/New_York")
        first = datetime(2025, 11, 2, 1, 30, tzinfo=zone)
        later = first.replace(fold=1)
        self.assertFalse(visible_at(EvidenceRecord(first, later, {}), first))

    def test_invalid_inputs(self):
        case = cases()["on-time"]
        record = case["records"][0]
        for change in [
            dict(records=[record, record]), dict(records=None), dict(id=""),
            dict(decision_time=case["start"]), dict(start="2026-01-01T12:00:00"),
            dict(start="2026-01-01T12:00:00.0000001Z"), dict(extra=True),
            dict(records=[dict(record, available_at=case["start"])]),
            dict(coverage=dict(status="complete", known_at=case["start"])),
            dict(coverage=dict(status="ok", known_at=case["end"])),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                audit(dict(case, **change))

    def test_cli_findings_and_clean(self):
        for name, code in [("mixed", 1), ("empty", 0), ("outage", 1)]:
            result = run_cli(json.dumps(cases()[name]))
            self.assertEqual(result.returncode, code, result.stderr)
            self.assertEqual(json.loads(result.stdout), audit(cases()[name]))

    def test_bad_batch_has_no_partial_output(self):
        first = json.dumps(cases()["empty"])
        for data in ("", first + "\n" + first, first + '\n{"id":"x","id":"y"}'):
            result = run_cli(data)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            if data:
                self.assertIn("line 2", result.stderr)
