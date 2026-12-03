# Data

- `raw/`: original inputs, ignored by Git, recorded by `raw.dvc`.
- `proc/`: computed datasets/models, ignored by Git, owned by DVC stages.
- `aux/`: small curated helper inputs tracked by Git.
- `remote/`: default DVC storage, ignored by Git and DVC.

`make init` creates missing directories. See [provenance](../wiki/data.md) and
[the workflow](../wiki/workflow.md) for acquisition, snapshots, and restoration.
