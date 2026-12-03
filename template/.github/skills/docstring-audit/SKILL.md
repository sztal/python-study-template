---
name: docstring-audit
description: Audit documentation of project-local helpers and relevant script interfaces.
---

# Docstring Audit

Focus on public behavior in `src/project`, using NumPy-style docstrings and
examples consistent with current code. Document stage or utility arguments when
in scope, without treating every exploratory cell as a public API. Inspect
existing test discovery rather than introducing a documentation-site build.

Record confirmed unresolved code defects in `BUGS.md`; do not fix them during
this audit. Run applicable formatting and focused example checks. Ordinary
docstring edits do not require datasets or full study reproduction.
