---
name: fix-bugs
description: Fix confirmed study or local-helper bugs with focused validation.
---

# Fix Bugs

Confirm each requested bug or `BUGS.md` entry against current code and data
versions. Remove stale entries instead of restoring obsolete behavior. Make the
smallest fix; add meaningful local-helper regressions where appropriate. For
stage bugs use a small fixture or targeted guarded reproduction with available
inputs. Never rewrite raw inputs to make a computation pass.

Run relevant checks and hooks. Distinguish missing data from test failures.
Remove a confirmed entry only after validating the fix; keep the ledger itself.
Avoid unrelated refactors, data refreshes, or whole-study reproduction.
