---
name: pipeline-audit
description: Audit resolved DVC stages, data dependencies, parameters, ownership, and reproducibility.
---

# Pipeline Audit

Inspect current `dvc.yaml`, parameters, scripts, helpers, environment definitions,
and `.dvcignore`, then run `make check`. The checker reads resolved current
stages, including expansions, working directories, metrics, and plots; a previous
`dvc.lock` is not the source of truth for declarations.

Audit dependency completeness, parameter keys, deterministic behavior, distinct
cached outputs, symlink/path boundaries, and missing provenance. Use
`make data-status` separately to inspect data availability. Do not use data-add
to conceal changed inputs. Perform targeted guarded reproduction only when the
requested audit needs it and inputs are available. Record confirmed defects in
`BUGS.md` and report structural findings separately from unperformed computation.
