# Replay audit · protocol 1

**Question.** For one stream and one predicate, did any matching event occur
in the closed interval [start, end], according to evidence usable by decision time D?
Require start ≤ end ≤ D. Pre-filter the records and the coverage claim to the
same source, predicate and window. Ties at D count as visible. Use a finer clock
or a sequence-aware system if that convention is unsafe.

## Comparisons

Each row is an independent snapshot, with a final export of records and at
most one coverage statement about this exact query. Use the same export for all rules.

| Rule | YES if any in-window event satisfies | Otherwise |
|---|---|---|
| A · event | no extra condition | NO |
| B · acquired | acquired_at ≤ D | NO |
| U · usable | available_at ≤ D | NO |
| G · guarded | available_at ≤ D | NO only with a timely complete statement, else UNKNOWN |

U isolates publication delay from the missingness policy. G uses conventional
fields. It does not implement the full E or F of the [research plan](experiment_plan.md).
Coverage must be known by D. A later statement is ignored, even if it describes
an earlier interval. A positive witness suffices even during an outage.
Only a trustworthy collector can attest completeness. A finished request alone
is insufficient. An incorrect attestation can produce a wrong NO.

## Fixed checks

[Cases](../examples/cases.jsonl) and [expected answers](../examples/expected.json)
are hand-authored synthetic specifications. For each rule count one error per
case where the answer differs, broken down by predicted YES, NO or UNKNOWN.
Separately count cases admitting at least one not-yet-usable record, including
cases with a correct YES from another witness. For A and B these are precisely
the cases with nonempty event_leaks and acquisition_leaks respectively.
U and G exclude those records by construction.

A simpler rule suffices on a subset when it returns the expected answers and
admits no unavailable records there. No frequency, cost or external validity
estimate follows from these deliberately selected cases. The expected answers
encode a policy, not independent measurements of ground truth. Preserve v1
fixtures for comparisons. Version changes to the policy separately.
