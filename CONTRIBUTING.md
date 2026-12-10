# Contributing a replay case

Start with a minimal synthetic snapshot following the [input guide](docs/input.md).
Open an issue or pull request describing the expected answer, the actual output,
and what the decision process could read at the cutoff. Include the Python
version and the command that reproduces the difference. Remove personal data,
credentials, raw payloads and private identifiers.

For code changes add a failing regression test first. Keep the v1 fixtures
stable. Put new policy proposals in a separate example with their assumptions
and a control where the existing rule succeeds.

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 examples/compare.py
```

To report downstream use, a public link to the integration and one concrete
finding or limitation are useful. Please get permission before sharing logs.
