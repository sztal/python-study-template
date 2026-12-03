---
name: investigate
description: Investigate study behavior, helpers, or pipeline failures without fixing existing source.
---

# Investigate

Start from the reported command, stage, helper, notebook, or parameter. Read
`AGENTS.md`, `wiki/workflow.md`, `dvc.yaml`, and the relevant provenance before
interpreting results. Separate structural errors from missing data or a changed
raw snapshot. Use `make check` for structure and targeted reproduction only when
the investigation needs it and the inputs are available. Do not silently acquire
data, refresh snapshots, or rerun the entire study.

Do not modify existing source, tests, configuration, or documentation during an
investigation. Record confirmed source bugs in `BUGS.md`, with source file and
line, a one-sentence description, and minimal reproduction. Create the ledger if
needed, remove only clearly stale entries, and never delete the file. Report
facts, hypotheses, evidence, data/code versions, unavailable checks, and a minimal
fix direction. Missing data alone is not a confirmed source bug.
