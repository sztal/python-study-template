---
name: update-readme
description: Update study setup, layout, commands, and documentation links in the README.
---

# Update Readme

Inspect the README, `pyproject.toml`, Makefile, bootstrap, DVC definitions,
notebook conventions, and wiki. Describe the study's actual purpose, environment,
local helpers, data ownership, and workflow. Link provenance and methods instead
of duplicating them. Distinguish a configured pipeline from recorded findings.

Use local `make init` setup, not PyPI or VCS package-install instructions.
Explain explicit snapshots/transfers and guarded reproduction. Verify URLs and
commands; never invent hosted repositories or published results. Keep changes
limited to the README and run applicable Markdown checks, not full analyses.
