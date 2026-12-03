# DVC stage scripts

Keep computational entry scripts here and declare them in `dvc.yaml`, including
inputs, parameters, helper code, and environment definitions. See the
[workflow example](../wiki/workflow.md). Each stage owns distinct paths beneath
`data/proc` or `output`. `render_notebook.py` is an available rendering utility;
see [notebook conventions](../notebooks/README.md) to register a stage.
