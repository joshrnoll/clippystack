---
name: retro
description: Explicit-only. Run a retrospective on the primary task handled in the current session and recommend improvements to docs, access, tooling, and the dev environment. Use on /retro or when the user asks for a retro or retrospective on the session.
disable-model-invocation: true
---

# Retro

Look back over this session and review how the primary task went — not the result itself, but the friction on the way there. The goal is to find changes to the repository, its docs, or the environment that would make the next agent's run on a similar task faster and more direct.

## Scope

Identify the primary task first and state it in one sentence. Ignore side conversations unless they were forced by the primary task.

Base every finding on something that actually happened in this session: a file you read, a command you ran, an error you hit, time spent waiting. Cite it (file path and line, command, error message, or a rough duration). Don't speculate about problems you didn't run into, and don't pad a category to make it look covered — "nothing to report" is a valid answer.

## What to review

**Bad guidance.** Did instructions in `AGENTS.md`, `CLAUDE.md`, a README, a skill, or another doc send you in the wrong direction? Look for instructions that were stale, wrong, contradicted the code, or pushed you toward an approach you later backed out of. Name the file and the exact instruction.

**No-op documentation.** Did you read instructions that didn't change what you did? Flag guidance that restates what the code, config, or `--help` output already makes obvious — module inventories, restated defaults, control flow descriptions. These cost context on every run and drift out of date. Distinguish these from docs that supplied something code can't: rationale, constraints, setup steps, or non-obvious conventions.

**Access.** Were you missing anything needed to do the task properly? Examples: credentials, MCP servers that needed auth, permissions that were denied, network or sandbox restrictions, private repos, missing CLIs. Note what you did instead (worked around it, asked the user, skipped verification) and what it cost.

**Yak shaving.** Did you have to fix something unrelated before you could work on the task? Examples: a broken dependency, a lockfile out of sync, unrelated failing tests, a misconfigured linter, a stale generated file. Note whether the fix belongs in this change or should be tracked separately.

**Performance.** What slowed the task down beyond its inherent complexity? Examples: a slow or bloated test suite run for a small change, no way to run a targeted subset of tests, a slow or flaky `make` recipe or dev environment bring-up, long builds, heavy install steps, commands that needed retries or long timeouts. Give rough timings where you have them.

## Output

Use the categories above to guide your review, not to structure your reply. Talk it through conversationally, the way you'd debrief a teammate: briefly say what the task was, then give up to three actionable recommendations, highest leverage first. For each one, say what happened, what it cost, and the specific change you'd make — the file and edit, the command or recipe to fix, the access to grant, or the issue to file. Leave out lower-value findings rather than listing them. If nothing is worth changing, say so.

Don't apply any recommendations yourself. After presenting the retro, offer to make the doc or config changes that are in reach of this repository.
