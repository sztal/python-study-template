---
name: render-notebook
description: Execute notebook sources in the project kernel and save reproducible notebook and HTML outputs.
---

# Render Notebook

Read `notebooks/README.md`. Prefer `.py` percent-cell sources; preserve cell order
and declare required datasets/parameters. Use `stages/render_notebook.py` with
an input source and distinct subdirectory beneath `output/notebooks`. It executes
in a fresh project-environment kernel from the study root and writes an executed
notebook and HTML. Repair a missing/stale kernel with `make init`.

For pipeline rendering, register source, renderer, helpers, environment files,
and consumed inputs/parameters in a DVC stage, with the destination directory as
its cached output. Validate structure and use `make repro STAGE=name` when data
is available. Report artifact paths and execution results, and keep sources free
of sensitive execution output. Never present unexecuted placeholders as findings.
