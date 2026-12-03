# Data provenance

No study datasets are configured yet. For each dataset record its source and
acquisition date, version or checksum, license/access restrictions, units, schema,
and any selection criteria. Never put credentials or sensitive data in Git.

Acquisition utilities belong in `scripts/`. Acquire original inputs into
`data/raw/`; computations must leave them unchanged. Small curated lookup tables
or other auxiliary inputs belong in Git-tracked `data/aux/`.

After an intentional raw-data change, inspect it, update this provenance record,
and run `make data-add`. Review and commit `data/raw.dvc` with the relevant code
and documentation. Initialization never refreshes an existing snapshot.

Restore recorded inputs with `make data-pull` after configuring access to the
remote. If storage is unavailable, acquire the exact recorded version using the
provenance instructions, then inspect `make data-status`. Do not replace recorded
metadata simply to silence a missing-data error.
