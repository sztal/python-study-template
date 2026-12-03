---
name: tidy-code
description: Organize Python helpers, stage scripts, or notebooks while preserving behavior and public interfaces.
---

# Tidy Code

Keep the requested scope. Move complete definitions and attached documentation;
do not split modules or change exports unless requested. Within classes group
attributes, dunders (initialization first), properties, alternative constructors,
public methods, then private helpers. Keep related operations together rather
than alphabetizing them mechanically.

Within functions group validation, preparation, computation, and result handling
where dependencies permit. Preserve evaluation and exception order, side
effects, decorators, registration, field order, and default arguments. Keep
module docstrings and imports first, shared globals next, then related
operations. Use short comments only for substantial non-obvious blocks.

Follow `STYLE.md` for the selected Python minor's annotations and imports.
Report expensive imports worth investigating rather than changing startup
semantics as part of tidying. Preserve notebook cell order, stage contracts,
parameter use, and output ownership. Check the diff for behavioral changes and
run focused checks; formatting alone does not require study reproduction.
