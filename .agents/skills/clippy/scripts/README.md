# Principle generator

`sync_principles.py` reads sibling `principle-*` skills. Each leaf supplies its H1 title and three frontmatter metadata values:

- `principle-group` selects a group from `GROUPS` in the script.
- `principle-when` states when the principle applies.
- `principle-rule` states its rule.

The script generates the marked block in `clippy/SKILL.md` and each leaf's `agents/openai.yaml`. Existing entries keep their order within each group. New leaves append in directory-name order. It also checks bold principle citations in Markdown files under `.agents/skills`, outside backtick and tilde fences. Citations with angle brackets are placeholders.

## Run the generator

From the repository root, run:

```sh
	python3 .agents/skills/clippy/scripts/sync_principles.py
	python3 .agents/skills/clippy/scripts/sync_principles.py --check
	python3 -m unittest discover -s .agents/skills/clippy/scripts -p 'test_*.py'
```

The script uses Python 3 and its standard library. It finds the repository root from its own location. `--root REPO` selects another tree. Write mode prints each changed path. `--check` writes nothing and reports stale files with a unified diff.

The exit codes are:

- `0` means all files match or regeneration succeeded.
- `1` means content is invalid, a citation is unresolved, or generated content is stale in check mode.
- `2` means an operational error occurred, such as an unreadable file or missing index markers.

The script validates inputs and reads existing outputs before it writes any file. A write failure returns `2`. It does not roll back earlier writes.

## Frontmatter subset

Frontmatter starts on the first line with `---` and ends with another `---`. Blank lines are allowed. Top-level keys use letters, digits, hyphens, or underscores and start with a letter. Each key has one scalar on the same line. The only nested map is `metadata:`, with scalar entries indented by exactly two spaces. Duplicate keys are errors.

Scalars are plain text or double-quoted strings. Plain `true` and `false` are booleans. Other plain values are strings. Double-quoted strings use JSON escapes. Plain text cannot start with a YAML collection, quote, tag, anchor, alias, comment, or block-scalar indicator. A leading `-`, `?`, or `:` cannot precede whitespace or end the value. A colon followed by whitespace, a trailing colon, and a hash preceded by whitespace require double quotes. Comments, single quotes, lists, flow maps, multiline values, and other YAML syntax are unsupported. Unsupported syntax reports the leaf path and line.

Each leaf requires `name`, a nonempty `description`, and the boolean `disable-model-invocation: true`. Its name must match its directory and start with `principle-`. Its body starts with an H1. The H1 supplies the index title and `interface.display_name`. The generator sets `policy.allow_implicit_invocation` to `false`.

All three metadata keys are required. The group must appear in `GROUPS`. The when and rule values are single-line strings that end with a period and have no surrounding whitespace. Quote them when plain scalar syntax would be ambiguous.
