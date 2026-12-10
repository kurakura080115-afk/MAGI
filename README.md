# MAGI · Audit decision-time replay

**Would your backtest still make the same call with only the evidence it could use then?**

MAGI checks event logs for two ways a replay can mislead you. A late record
can slip into an earlier decision. A collector outage can look like zero events.
Run the audit locally on JSON Lines with Python 3.11+ and no runtime dependencies.

## Reproduce one mistake

At 12:05 a service asks whether any alerts occurred from 12:00 through 12:04.
An alert occurred at 12:02. The collector received it at 12:08 and the index
exposed it at 12:09. There was no proof of complete coverage at 12:05.

| Replay rule | Answer at 12:05 | Why |
|---|---|---|
| A · Event time | YES | The final export includes the 12:02 alert. |
| B · Acquisition time | NO | The collector had no matching record yet. |
| U · Availability time | NO | The index had no matching record yet. |
| G · Availability + coverage | **UNKNOWN** | Nothing usable established either answer. |

Adding a second timestamp changed the direction of the error. What evidence
would justify NO? Compare the **empty** and **outage** cases below.

### Try all 11 cases

From a checkout on macOS or Linux, no install or API key needed.

```sh
git clone https://github.com/kurakura080115-afk/MAGI.git
cd MAGI
PYTHONPATH=src python3 examples/compare.py
```

| Rule | Wrong YES | Wrong NO | Wrong UNKNOWN | Cases with leakage |
|---|---:|---:|---:|---:|
| A | 2 | 4 | 0 | 3 |
| B | 1 | 5 | 0 | 1 |
| U | 0 | 6 | 0 | 0 |
| G | 0 | 0 | 0 | 0 |

These are **synthetic regression cases** with [declared expectations](examples/expected.json).
They test a policy. They cannot estimate prevalence or prove that a new architecture
is needed. In **mixed**, all four answers are correct, yet A uses an extra record
that arrived too late. In **on-time**, A alone suffices.

[Protocol and scoring](docs/protocol-v1.md) · [Input cases](examples/cases.jsonl) · [Research plan](docs/experiment_plan.md)

## Check your own data

Each line describes one decision, one query and its matching records from a
later export. Start with the [input guide](docs/input.md) or edit one line of
the example file. The CLI writes one JSON object per decision to stdout.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
magi-audit examples/cases.jsonl
magi-audit --check examples/cases.jsonl  # exits 1 on purpose
```

Use `--check` in CI to flag an event-time replay that admits unavailable
records or disagrees with the guarded answer. Exit codes are 0 for success,
1 for findings in check mode and 2 for invalid input. Use `-` for stdin.
The command validates the entire batch in memory before printing results.

### Python API

```python
from magi_evidence import audit

snapshot = {
    "id": "alerts-eu",
    "start": "2026-01-01T12:00:00Z",
    "end": "2026-01-01T12:04:00Z",
    "decision_time": "2026-01-01T12:05:00Z",
    "records": [],
}
assert audit(snapshot)["G"] == "UNKNOWN"

snapshot["coverage"] = {"status": "complete", "known_at": "2026-01-01T12:05:00Z"}
assert audit(snapshot)["G"] == "NO"
```

Only use a complete claim when you can substantiate it. MAGI trusts your
timestamps and scope. The diagnostic fields intentionally reveal later evidence.
Keep them out of decision features. The original [visible_at API](examples/late_arrival.py)
checks acquisition alone.

## Development

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Early research software. A useful contribution is a small case where a simpler
rule suffices or the guarded rule fails. See [contributing](CONTRIBUTING.md).
Released under the [MIT license](LICENSE).
