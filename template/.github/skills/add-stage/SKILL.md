---
name: add-stage
description: Add or modify a DVC computation with explicit inputs, parameters, and owned outputs.
---

# Add Stage

Read `wiki/workflow.md`, `dvc.yaml`, `params.yaml`, and existing relevant code.
Put computational entry scripts in `stages/` and reusable helpers in
`src/project/`. Run scripts with `uv run --locked python`. Declare scripts,
relevant helpers (all of `src/project` is acceptable), raw/auxiliary inputs,
`pyproject.toml`, `uv.lock`, and `.python-version` as dependencies. Declare consumed
parameter keys, including random seeds where used.

Outputs, metrics, and plots must occupy distinct files/subdirectories strictly
beneath `data/proc` or `output`. Never output into raw inputs, external locations,
or an enclosing snapshot. Keep caching on unless a specific need is documented.
Run `make check`; validate the new computation with a small fixture or targeted
`make repro STAGE=name` when inputs are available. Update methods/provenance and
report missing validation. Do not snapshot changed raw data implicitly.
