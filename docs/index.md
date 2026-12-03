# python-study-template

This local Copier template creates reproducible studies with uv, DVC, a small
editable `src/project` package, percent-cell Python notebooks, and a Markdown wiki.

## Generate

From the template checkout:

```sh
uv run copier copy --trust . /path/to/my-study
cd /path/to/my-study
make init
make check
```

Initialization is repeatable and preserves existing lockfiles, Git branches, DVC
remotes, raw snapshots, and data. It installs the environment and local notebook
kernel without committing or transferring data.

## Study conventions

Original inputs live in `data/raw`, computed datasets in `data/proc`, and small
Git-tracked inputs in `data/aux`. Generated tables, figures, and notebooks belong
under `output`. DVC computations are scripts in `stages`, governed by `dvc.yaml`
and `params.yaml`. `make data-add` explicitly records raw changes; `make repro`
checks the snapshot and output ownership before running stages.

The default `data/remote` is local storage, not an independent backup. Configure
shared or durable storage when needed. The generated wiki documents provenance,
methods, restoration, notebook rendering, and dependency updates.

Generated studies have no CI or release workflow. The template retains its own
maintenance automation. Existing package-template projects require manual
migration; future study updates use Copier's merge workflow and preserve
runtime-owned DVC configuration, locks, metadata, and data.
