---
name: test-coverage-audit
description: Inspect optional coverage of local helpers and add meaningful missing tests.
---

# Test Coverage Audit

Use `make coverage` to inspect `src/project` behavior. Use a separate
`COVERAGE_FILE` if existing coverage results must be preserved. Coverage is
optional and has no threshold: prioritize error paths and public behavior over
line counts. Do not expand coverage scope to all notebooks or study scripts.

Add focused tests without requiring study datasets. Record confirmed source
bugs in `BUGS.md` for a separate fix. Report meaningful gaps, commands, results,
and limits; do not trigger study reproduction for coverage bookkeeping.
