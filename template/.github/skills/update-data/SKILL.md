---
name: update-data
description: Acquire or intentionally update raw inputs, provenance, and their DVC snapshot.
---

# Update Data

Establish the requested dataset/version from the task and `wiki/data.md`.
Inspect existing snapshot/status and acquisition utilities. Acquire original
inputs into `data/raw`; keep small curated helper inputs in `data/aux`.
Preserve unrelated user data. Record source, acquisition time, version/checksum,
license/access constraints, schema, and relevant selection decisions.

After an intentional raw change, inspect it and explicitly run `make data-add`.
Review `data/raw.dvc` with the provenance changes. For restoration use
`make data-pull` with the correct effective remote, without replacing recorded
metadata. Transfers occur only when part of the requested work. Reproduce
requested downstream stages using the guarded wrapper and report the input
version, changed metadata, validation, and any unavailable data.
