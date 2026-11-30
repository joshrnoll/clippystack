# Repository guidance

- Shared skills live in `.agents/skills/<name>/`. Keep supporting scripts and references with each skill.
- The `clippy` skill is the entry point. Its playbooks live in `clippy/playbooks/`, and principle leaves are the source of truth. After adding, renaming, or editing one, run `.agents/skills/clippy/scripts/sync_principles.py`. CI runs `--check`.
- Every skill that produces an HTML page builds it with `html-page`, which owns the shared template, styling rules, `build_page.py`, and delivery. Skills define page content, not page styling or delivery.
- Keep skills independent of a specific harness where practical; document required tools and environment assumptions in each skill.
- Keep the root README concise, with detailed setup in the relevant skill.
- Search the current tree and git history before rebuilding retired features.
- Read and follow sibling skills by a relative path from the file that mentions them, at least once per file. Use `[**name**](../name/SKILL.md)` or an inline-code path, with another `../` from `references/` or `playbooks/`. Run `python3 scripts/check_skill_refs.py` to check references.
