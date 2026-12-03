---
name: create-wiki
description: Create study overview, provenance, methods, workflow, or evidence pages under wiki/.
---

# Create Wiki

Read existing wiki pages and relevant source, configuration, and provenance.
Use `wiki/README.md`, `data.md`, `methods.md`, and `workflow.md` as the base
structure, adding only pages justified by the requested topic. Link facts to
code/data versions and artifacts where possible. Clearly mark assumptions,
unknowns, and planned work; never fabricate findings or provenance.

Keep the wiki durable rather than a session log or bug backlog. Confirmed source
bugs belong in `BUGS.md`. Check examples against actual commands; wiki examples
are not automatically pytest tests. Validate Markdown and links without running
the full study. Limit edits to requested wiki content.
