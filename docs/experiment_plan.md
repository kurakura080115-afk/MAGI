# Experiment plan

## Research question

When is a conventional timestamp sufficient, and when does it fail to reconstruct the information actually available at a historical decision point?

## Baselines

The project will begin with a ladder rather than assuming a preferred architecture.

### A. Event timestamp only

Store the time associated with the underlying event.

### B. Event time + acquisition time

Also store when the system obtained the evidence.

### C. Bitemporal representation

Represent multiple relevant notions of time explicitly.

### D. Bitemporal + acquisition log

Add operational evidence that acquisition actually occurred.

### E. Strong conventional stack

Add explicit coverage, missingness, provenance / lineage, and replay rules using ordinary database and logging techniques.

### F. Candidate MAGI abstractions

Only introduce additional abstractions where the preceding baselines leave a measurable failure or unacceptable implementation / maintenance burden.

## Failure cases to reproduce

- future leakage
- late-arriving evidence
- collector outage
- incomplete pagination
- API failure
- missing data treated as negative evidence
- inconsistent historical replay
- incorrect provenance / lineage

## Evaluation

Candidate metrics include:

- false ALLOW
- false NO
- future leakage
- unnecessary HOLD
- replay reproducibility
- implementation complexity
- maintenance burden
- root-cause time

The exact metric definitions must be frozen before comparative evaluation.

## Falsification rule

If a simpler baseline provides the required guarantees at comparable or lower cost, the more complex design should be reduced or rejected.
