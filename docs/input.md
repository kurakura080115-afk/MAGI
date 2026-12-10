# From collector logs to a snapshot

Suppose you are auditing an alert stream. Pick one tenant, alert type, region
and query window. Export matching records, including those that arrived late.
Use opaque IDs. Omit the payload. Save the following object on one line as
`alerts.jsonl` (shown expanded here).

```json
{
  "id": "queue-delay",
  "start": "2026-01-01T12:00:00Z",
  "end": "2026-01-01T12:04:00Z",
  "decision_time": "2026-01-01T12:05:00Z",
  "records": [
    {
      "id": "alert-42",
      "event_time": "2026-01-01T12:01:00Z",
      "acquired_at": "2026-01-01T12:02:00Z",
      "available_at": "2026-01-01T12:08:00Z"
    }
  ],
  "coverage": {"status": "partial", "known_at": "2026-01-01T12:04:30Z"}
}
```

Run `magi-audit alerts.jsonl`. The collector had alert-42 but a downstream
worker still had to publish it. Both A and B leak alert-42. U says NO and
G says UNKNOWN. Change only decision_time to 12:08 UTC. All four say YES.

| Field | Source |
|---|---|
| id | Unique nonblank string per decision in a file, or per record within a decision |
| start, end | Inclusive event-time bounds for the query |
| decision_time | Cutoff for the process being audited, at or after end |
| event_time | When the event occurred |
| acquired_at | First receipt by the collector |
| available_at | First time this process could read the usable record |
| coverage.status | complete, partial, outage or error |
| coverage.known_at | Time this statement was usable by the process |

Use ISO dates with T, hours, minutes, seconds, optional 1–6 fractional digits
and Z or a known numeric offset (±HH:MM). Event time must precede or equal
receipt, which must precede or equal availability. Out-of-window rows are
validated then excluded. If clocks disagree or a timestamp is missing, resolve
the uncertainty upstream before using this model. Do not invent arrival times.

## When is coverage complete?

Only assert completeness for this exact query when you can establish all
matching records through the end of the window were exposed to the process.
For example, a source watermark closing that interval plus a reconciled,
fully indexed export can support this. Finishing pagination while the source
is still backfilling cannot. Omit coverage if uncertain. A claim learned after
the decision is ignored. With multiple revisions, select the latest statement
known at the cutoff upstream. Never backdate a correction.

The format assumes immutable records, reliable clocks, one predicate per
snapshot and a trustworthy export. There is no cross-source join, retraction
history or independent validation of the collector. A false complete claim
can yield a false NO even if the final export exposes a contradiction.

## Output boundaries

G, coverage and witnesses use only information available by the cutoff.
Unverified coverage means absent or late. Witnesses are sorted usable IDs.
A, B and U are comparison answers. event_leaks and acquisition_leaks list
unusable IDs admitted by A and B. These retrospective diagnostics can change
when the export grows. A clean check only covers the supplied snapshots.
