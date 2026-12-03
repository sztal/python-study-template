# Methods

No computations are defined yet. Document each method, assumptions, dependencies,
validation, and limitations here as stages are added.

Put reusable logic in `src/project/`, DVC entry scripts in `stages/`, and
exploration in `notebooks/`. Use `project.paths` rather than working-directory
assumptions, and `project.params.load_params()` to read `params.yaml`.

Declare every parameter actually consumed by a stage, including `seed` when it
controls randomness. A seed alone does not ensure deterministic results: document
library versions, parallelism, platform requirements, and remaining variability.
Optional tests should target stable helper behavior, not require full datasets.
