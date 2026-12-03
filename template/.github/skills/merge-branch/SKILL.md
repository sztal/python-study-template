---
name: merge-branch
description: Prepare or perform an explicitly requested integration merge for a study.
---

# Merge Branch

Read the request and current branch configuration. Inspect source and target
branches, working tree, and relevant changes, preserving existing work. Review
source, pipeline/parameter changes, provenance, and DVC metadata together.
Run applicable checks and local-helper tests; use targeted computational
validation only when needed and data is available. Report missing evidence.

Only perform a merge when requested. For the configured integration branch,
use `git merge --squash` and create one descriptive commit with rationale and
validation in its body. Recheck if the target has moved. Do not add release or
changelog machinery. A merge does not imply a Git push or DVC data transfer;
report any remaining remote action.
