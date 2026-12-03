# Notebook sources

Prefer ordinary `.py` files with `# %%` code cells and `# %% [markdown]` text cells.
VS Code's Python and Jupyter extensions can execute them interactively. Select
the project `.venv` interpreter or the `Python (study)` kernel registered by
`make init`. Exploratory sessions may have hidden state; reproducible rendering
always uses a fresh kernel from this project's environment.

Render the configuration-only example explicitly:

```sh
uv run --locked python stages/render_notebook.py notebooks/example.py output/notebooks/example
```

This writes `example.ipynb` and `example.html`. Sources remain in `notebooks/`;
executed notebooks and HTML belong beneath `output/notebooks/`. The renderer
executes from the study root and does not permit external sources or outputs.
Keep notebook computations read-only with respect to raw inputs; declare any
additional artifacts in the owning stage.

For reproducible rendering, add a stage such as:

```yaml
stages:
  notebook:
    cmd: uv run --locked python stages/render_notebook.py notebooks/example.py output/notebooks/example
    deps:
      - notebooks/example.py
      - stages/render_notebook.py
      - src/project
      - pyproject.toml
      - uv.lock
      - .python-version
    params:
      - seed
    outs:
      - output/notebooks/example
```

Declare datasets and other parameters used by real notebooks as dependencies
and parameter keys. `.ipynb` sources are allowed when needed; avoid committing
execution outputs or sensitive content in source notebooks.
