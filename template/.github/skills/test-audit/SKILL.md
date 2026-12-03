---
name: test-audit
description: Audit optional tests for local helper behavior and meaningful edge cases.
---

# Test Audit

Focus on `src/project` and `tests`: public contracts, error handling, and
meaningful edge cases. Keep fixtures small and independent of real study data.
Use parametrization when it clarifies cases; avoid assertions mirroring the
implementation. Stage validation belongs in targeted computations or small
fixtures when that behavior is explicitly in scope.

Use `make test` or `uv run --locked --group test pytest PATH`. Record confirmed
source bugs in `BUGS.md` without mixing fixes into the audit. Report unavailable
checks; do not introduce a coverage gate or full-dataset test dependency.
