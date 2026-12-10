"""Audit independent decision snapshots. Only the guarded answer is as-of."""

from datetime import datetime, timezone
import re


def _fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys():
        raise ValueError(f"expected object with {', '.join(required)}")
    extra = obj.keys() - set(required) - set(optional)
    if extra:
        raise ValueError(f"unexpected fields: {sorted(extra)}")


def _time(obj, key):
    value = obj[key]
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-5][0-9]:[0-5][0-9]"
        r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value
    ) or value.endswith("-00:00"):
        raise ValueError(f"{key}: expected timestamp with known UTC offset")
    try:
        return datetime.fromisoformat(value).astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"{key}: invalid timestamp") from exc


def _id(obj):
    value = obj["id"]
    if not isinstance(value, str) or not value.strip():
        raise ValueError("id must be a nonempty string")
    return value


def audit(case: dict) -> dict:
    """Return A/B/U/G answers and retrospective record-level diagnostics."""
    _fields(case, ("id", "start", "end", "decision_time", "records"), ("coverage",))
    start, end, cutoff = (_time(case, k) for k in ("start", "end", "decision_time"))
    if not start <= end <= cutoff:
        raise ValueError("require start <= end <= decision_time")
    coverage = "unverified"
    if "coverage" in case:
        claim = case["coverage"]
        _fields(claim, ("status", "known_at"))
        if claim["status"] not in ("complete", "partial", "error", "outage"):
            raise ValueError("invalid coverage status")
        known = _time(claim, "known_at")
        if claim["status"] == "complete" and known < end:
            raise ValueError("cannot certify a window before it ends")
        if known <= cutoff:
            coverage = claim["status"]

    if not isinstance(case["records"], list):
        raise ValueError("records must be an array")
    seen, events, acquired, usable = set(), set(), set(), set()
    for row in case["records"]:
        _fields(row, ("id", "event_time", "acquired_at", "available_at"))
        key = _id(row)
        if key in seen:
            raise ValueError(f"duplicate record id: {key}")
        seen.add(key)
        event, arrival, ready = (
            _time(row, k) for k in ("event_time", "acquired_at", "available_at")
        )
        if not event <= arrival <= ready:
            raise ValueError(f"{key}: require event_time <= acquired_at <= available_at")
        if start <= event <= end:
            events.add(key)
            if arrival <= cutoff:
                acquired.add(key)
            if ready <= cutoff:
                usable.add(key)

    guarded = "YES" if usable else ("NO" if coverage == "complete" else "UNKNOWN")
    return {
        "id": _id(case),
        "A": "YES" if events else "NO",
        "B": "YES" if acquired else "NO",
        "U": "YES" if usable else "NO",
        "G": guarded,
        "coverage": coverage,
        "witnesses": sorted(usable),
        "event_leaks": sorted(events - usable),
        "acquisition_leaks": sorted(acquired - usable),
    }
