# Workflow

## Environment and initialization

Run `make init` from the study root. It preserves an existing root repository or
worktree and its branch. For a new repository it uses `[tool.study].initial-branch`.
It rejects an enclosing repository; move the study out of it or explicitly create
a separate repository at the study root. Git identity is only needed when you
choose to commit.

`uv.lock` is created only when absent. A stale existing lock fails initialization:
run `uv lock`, review the diff, and rerun `make init`. Keep `pyproject.toml`,
`uv.lock`, and `.python-version` in Git. For dependency updates, use `uv add`,
`uv remove`, or `uv lock --upgrade-package NAME`, then review and sync with
`uv sync --locked`. Keep DVC at 3.67.1 until the adapter and its resolved-stage
validation have been reviewed against a newer version. The build backend is
pinned separately because uv does not lock isolated build requirements.

Removing `.venv` and rerunning `make init` restores the environment. Interrupted
initialization can be resumed. If `.dvc/config` is missing but `.dvc` exists,
restore the config from Git; for an interrupted first initialization inspect the
remaining state and create an empty config before rerunning. Never use force
reinitialization to repair an existing study.

## Storage

The initial remote is `storage`, configured from `[tool.study].dvc-remote-url`.
Once any effective default remote exists, DVC configuration is authoritative;
changing the bootstrap setting does not reconfigure it.

For shared storage, explicitly configure and commit the shared URL:

```sh
uv run --locked dvc remote modify storage url /shared/study-storage
```

For a machine-specific override, leave shared configuration unchanged:

```sh
uv run --locked dvc remote modify --local storage url /mounted/study-storage
make data-pull
```

`.dvc/config.local` is ignored. Use it or environment variables for credentials.
Install a required backend with, for example, `uv add --group workflow 'dvc[s3]==3.67.1'`.
Configuring cloud storage does not transfer data. Explicitly run `make data-push`
or `make data-pull`. Local `data/remote` is separate from `.dvc/cache` but remains
inside this checkout: deleting the checkout deletes both. For independent
recovery use durable storage elsewhere and push before relying on it.

## Add computations

`dvc.yaml` begins with an empty `stages` mapping. Create a script and register it,
for example (illustrative names, not an already implemented computation):

```yaml
stages:
  prepare:
    cmd: uv run --locked python stages/prepare.py
    deps:
      - stages/prepare.py
      - src/project
      - data/raw/observations.csv
      - data/aux/categories.csv
      - pyproject.toml
      - uv.lock
      - .python-version
    params:
      - seed
      - prepare
    outs:
      - data/proc/prepared
```

Add a `prepare` mapping to `params.yaml` containing this computation's settings.
Use narrower parameter keys when appropriate. Keep scripts, relevant helper code,
raw/auxiliary inputs, and environment definitions as dependencies. Every DVC stage
must declare its inputs and owned outputs, including metrics and plots.

Use distinct files or subdirectories below `data/proc` or `output`. Outputs are
cached by default. Never put computational outputs in `data/raw`, external paths,
or the roots `data/proc`/`output`; never add an enclosing snapshot over stage
outputs. Keep caches and bytecode in `.dvcignore`, but do not hide raw/computed
inputs there. The validator resolves foreach/matrix expansions and working
directories from current stage definitions, independently of `dvc.lock`.

## Reproduce and record

1. Acquire or restore raw inputs; see [provenance](data.md).
2. For intentional raw changes, review them and run `make data-add` explicitly.
3. Run `make check`, then `make repro` or `make repro STAGE=prepare`.
4. Review data/output changes and commit `dvc.yaml`, `dvc.lock`, `data/raw.dvc`,
   parameters, environment locks, relevant source, and provenance together.
5. Run `make data-push` when you intend to transfer the recorded artifacts.

Use the Make wrapper for reproduction: plain `dvc repro` can automatically accept
changed raw snapshots. The wrapper rejects changed or missing raw inputs first.
`make check` checks structure without requiring data or reproducing analyses.
Hooks never execute stages or transfer data. Existing Git hooks are preserved by
pre-commit's migration mode; DVC's automatic transfer hooks are not installed.

## Template updates

Keep `.copier-answers.yml` and use `copier update --trust` with the original
accessible template checkout. Start with committed source/metadata and available
backups, review the merge and any conflict files, then run `make init` and
`make check`. Copier merges tracked template changes with study customizations.
Runtime-owned `.dvc/config`, `.dvc/config.local`, `data/raw.dvc`, lockfiles, data,
and generated outputs are not supplied by the template and must be preserved.
Do not overwrite conflicts or refresh raw snapshots to complete an update.

Older package-template projects need manual migration into a freshly generated
study: move helpers into `src/project`, update imports, move computations into
`stages`, transfer provenance and data deliberately, then register DVC stages.
Review old CI, release, packaging, and environment files before removing them.
