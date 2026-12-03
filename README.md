# python-study-template

A Copier template for reproducible studies using uv, DVC, an editable local
`project` helper package, percent-cell Python notebooks, and a Markdown wiki.
The generated project starts with an empty pipeline and no study findings.

## Generate a study locally

Install Git, uv, and Make. From this template checkout run:

```sh
uv run copier copy --trust . /path/to/my-study
cd /path/to/my-study
make init
make check
```

Use an absolute local path to this checkout when generating from elsewhere.
No hosted template repository is assumed. Copier extensions require `--trust`;
inspect a template before trusting it.

Choose a name, description, author, license, initial branch, Python minor
(3.13 by default, also 3.14 or 3.15), and DVC remote/backend. Helpers always live
in `src/project`. The environment uses only the chosen minor and uv locks its
dependencies. DVC is pinned to 3.67.1 because structural validation uses its
resolved-stage API.

`make init` is repeatable: it preserves branches, existing locks, remote settings,
raw snapshots, and user data, and restores missing directories/environments.
It creates no commit and transfers no data. An enclosing Git repository must be
resolved explicitly; root repositories and worktrees are supported.

## Generated workflow

- `data/raw`: original inputs, Git-ignored, snapshotted explicitly by DVC.
- `data/proc`: computed data/models owned by DVC stages.
- `data/aux`: small curated Git-tracked inputs.
- `data/remote`: default local remote, ignored by Git and DVC.
- `output/tables`, `output/figures`, `output/notebooks`: generated artifacts.
- `stages`: computational/rendering scripts, declared in `dvc.yaml`.
- `scripts`: acquisition and maintenance utilities.
- `notebooks`: sources, preferring `.py` percent-cell scripts.
- `src/project`: editable helpers, with optional tests and typing.
- `wiki`: provenance, methods, workflow, and evidence.

`make data-add` records intentional raw changes. `make repro [STAGE=name]`
validates current declarations and raw snapshots before reproducing. `make check`
works without downloaded datasets. Data transfers use explicit `make data-push`
and `make data-pull`. Local storage inside a checkout is not an independent
backup; configure durable/shared storage for recovery and collaboration.

Generated hooks use uv-managed local tools and do not execute analyses or
transfer data. Generated projects have no CI, publishing, release scripts,
changelog machinery, documentation-site build, or multi-version test matrix.
The template repository retains its own maintenance tooling.

## Updating studies

Keep the original template checkout accessible and retain `.copier-answers.yml`.
After committing study changes, use `copier update --trust`, review the merge,
resolve conflicts, and run `make init` and `make check`. Runtime-owned DVC config,
raw metadata, lockfiles, ignored datasets, and outputs are not template files.
Copier merges changes to customized template-owned files; conflicts need review.

This is a clean break from the earlier package template. Migrate older projects
manually into a fresh study: move local helpers and update imports, separate
acquisition from computations, preserve data/provenance, define DVC stages, and
review obsolete packaging, CI, and release files before removing them.

## Maintaining this template

`copier.yaml` defines answers; `template/` holds generated content; `extensions/`
and `licenses/` support rendering. `tests/` exercises generation and real local
DVC workflows; `scripts/release.py` is this repository's maintenance release tool.
Historical release notes remain archival and are not maintained for new changes.

```sh
uv run pytest
uv run pre-commit run --all-files
uv run --group docs zensical build --clean
```

Integration tests create disposable projects, environments, repositories, and local
DVC storage. They use installed Python versions and uv's dependency cache; the
first run may need network access to resolve/install dependencies. Cloud remote
tests configure URLs without accessing cloud services. Interpreter checks that
cannot run are reported as skipped. Keep generated Python headers, Ruff bans,
and `STYLE.md` consistent with the selected minor's annotation/import policy.
