# MAGI

MAGI is an early-stage research repository for testing a narrow question:

> **Are ordinary timestamps enough to reconstruct what was actually knowable at a decision point?**

This repository does **not** assume the answer is “no.”
The goal is to compare simple timestamp-based baselines with stronger evidence-tracking approaches and let reproducible experiments decide what is actually necessary.

## Why this exists

In real-world collection pipelines, several different things can be confused:

- an event happened,
- a source published something,
- a collector observed it,
- the system acquired it,
- the evidence became available to a decision process.

Those times can differ.

A database row with a timestamp may also be missing for many reasons: the event never happened, the collector was down, pagination was incomplete, an API failed, or the evidence arrived later.

MAGI starts from a conservative rule:

> **Not observed is not the same as did not happen.**

The project will test when that distinction materially changes replay, auditability, or decisions—and when a simpler design is sufficient.

## Current scope

This repository is intentionally small. The first experiments focus on:

1. `event_time` — when the underlying event occurred.
2. `acquired_at` — when the system obtained the evidence.
3. `decision_time` — the point in time whose information set we want to reconstruct.
4. coverage gaps — intervals where the collector cannot support strong negative conclusions.
5. late-arriving evidence — evidence about past events that was unavailable at the original decision time.

The first baseline is deliberately simple: **timestamp-only**.

Future experiments may compare:

- event timestamp only,
- event time + acquisition time,
- bitemporal representations,
- acquisition logs,
- explicit coverage / missingness,
- provenance and derivation metadata.

## Non-goal

This repository is **not** intended to prove that a complex architecture is always better.

If a simpler timestamp-based design provides the same guarantees with lower implementation and maintenance cost, that is a valid and useful result.

## Minimal example

```python
from datetime import datetime, timezone
from magi_evidence import EvidenceRecord, visible_at

record = EvidenceRecord(
    event_time=datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc),
    acquired_at=datetime(2026, 12, 9, 12, 8, tzinfo=timezone.utc),
    payload={"claim": "example"},
)

decision_time = datetime(2026, 12, 9, 12, 5, tzinfo=timezone.utc)

assert visible_at(record, decision_time) is False
```

The event happened before the decision, but the evidence had not yet been acquired. A historical replay should not silently give the decision process information it did not have.

## Status

Very early research prototype.

The repository is being built incrementally from small reproducible failure cases before introducing larger abstractions.

## License

MIT
