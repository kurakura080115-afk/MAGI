"""Reproduce protocol v1 from the repository root."""

import json
from pathlib import Path

from magi_evidence.__main__ import read_cases

folder = Path(__file__).parent
expected = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
with (folder / "cases.jsonl").open(encoding="utf-8") as stream:
    rows = list(read_cases(stream))
if set(expected) != {r["id"] for r in rows}:
    raise ValueError("case IDs differ from expected answers")

print("case            A        B        U        G        expected")
for row in rows:
    answers = [row[k] for k in "ABUG"] + [expected[row["id"]]]
    print(f"{row['id']:15}", " ".join(f"{x:8}" for x in answers).rstrip())
print("\nrule  wrong YES  wrong NO  wrong UNKNOWN  leaked cases")
for rule in "ABUG":
    errors = [r[rule] for r in rows if r[rule] != expected[r["id"]]]
    key = {"A": "event_leaks", "B": "acquisition_leaks"}.get(rule)
    leaks = sum(bool(r[key]) for r in rows) if key else 0
    print(f"{rule} {errors.count('YES'):12} {errors.count('NO'):9}"
          f" {errors.count('UNKNOWN'):14} {leaks:13}")
