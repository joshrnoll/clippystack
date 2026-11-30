---
name: gh-stack
description: Use GitHub's native Stacked PRs (the `gh stack` CLI) when a change is big enough to split into a chain of dependent pull requests, or when the user asks for stacked PRs. Replaces the old workaround of hand-setting base branches off each other and cross-linking PRs in the description — GitHub now understands stacks natively (stack map, cascading rebase, atomic bottom-up merge). Trigger on "stack this", "stacked PRs", "split this into a stack", or a diff too large for one reviewable PR.
disable-model-invocation: true
---

# GitHub Stacked PRs (`gh stack`)

GitHub has a **native Stacked PRs feature**. A stack is an ordered chain of PRs
where each PR targets the branch of the PR below it, ultimately landing on trunk
(`main`). GitHub understands the chain end-to-end: it renders a stack map in the
PR UI, evaluates branch protection / required checks / CODEOWNERS / CI as if every
PR targeted the stack base, supports a one-click cascading rebase, and merges the
stack bottom-up in a single atomic operation.

**Use this feature instead of the old workaround.** Do not hand-create branches
that base off each other and merely mention the sibling PRs in the description.
That workaround produces PRs GitHub treats as unrelated. Drive stacks through
`gh stack` so GitHub records the real relationship.

## When to reach for a stack

- The work naturally decomposes into dependent layers (e.g. data models →
  API endpoints → frontend → tests) and each layer is independently reviewable.
- A single PR's diff is too large to review well.
- The user explicitly asks for stacked PRs.

If the change is one cohesive unit, a normal single PR is still correct,
regardless of size — don't force a stack.

## Prerequisites

The feature lives in a `gh` CLI extension. Check it's installed:

```bash
gh extension list | grep -i gh-stack || echo "not installed"
```

If it's missing, **stop and warn the user** — don't silently change their
tooling. Offer to install it:

```bash
gh extension install github/gh-stack
```

Requires `gh` v2.0+ (authenticated via `gh auth login`) and Git 2.20+.

## Core workflow

```bash
# 1. Start the stack (creates + checks out the first/bottom branch on main)
gh stack init data-models

# 2. Work the bottom layer, then commit normally
git add . && git commit -m "feat: add shared data models"

# 3. Add the next layer on top (creates + checks out a new branch)
gh stack add api-endpoints
git add . && git commit -m "feat: add API endpoints"

gh stack add frontend
git add . && git commit -m "feat: wire up frontend"

# 4. See the whole stack any time
gh stack view            # full view; --short for one line per branch; --json for data

# 5. Publish — PUSHES + CREATES PRs. Get permission first.
gh stack submit          # creates a PR per branch with correct base chaining,
                         # then links them into a Stack on GitHub
```

`gh stack add -Am "message"` folds staging + commit + branch creation into one
step (auto-names the branch from the commit message if you omit a name). Use
`gh stack submit --open` to open PRs ready-for-review instead of draft, and
`--auto` to skip the interactive editor (auto-generated titles) in
non-interactive/CI contexts.

## Making changes to a lower layer

Never hack a lower-layer fix in at the top. Navigate down, fix it where it
belongs, then cascade the change upward.

```bash
gh stack down                 # or: gh stack checkout api-endpoints
git add . && git commit -m "fix: correct endpoint validation"
gh stack rebase --upstack     # replay every branch above onto the fix
gh stack push                 # publish rebased branches (needs permission)
gh stack top                  # return to where you were working
```

Navigation commands (no branch names to remember): `gh stack up [n]`,
`gh stack down [n]`, `gh stack top`, `gh stack bottom`, `gh stack trunk`,
`gh stack switch` (interactive picker), `gh stack checkout <stack#|pr#|url|branch>`.
"Up" moves away from trunk; "down" moves toward it; the bottom branch is closest
to `main`.

## Keeping the stack current

- `gh stack rebase` — fetch + cascading rebase of the whole stack onto the latest
  trunk and each branch onto the one below it. `--downstack` / `--upstack` limit
  the range; `--no-trunk` rebases branches onto each other without touching trunk.
  On conflict it pauses: resolve, `git add`, then `gh stack rebase --continue`
  (or `--abort` to restore the pre-rebase state).
- `gh stack push` — force-push (`--force-with-lease`) rebased branches. Does not
  touch PRs. **Publishing — needs permission.**
- `gh stack sync` — one-shot fetch + reconcile-remote-stack + fast-forward trunk +
  cascading rebase + push + PR-state sync, plus prompts to prune merged branches
  (`--prune` to auto-prune). Use after a bottom PR merges, or to pull in PRs
  someone added to the stack on GitHub. **Publishing — needs permission.**

A linear history between branches is **required** to merge — if the stack goes
non-linear (e.g. after a lower branch changed), rebase before merging. Prefer the
CLI rebase over the web "Rebase Stack" button when commit signing matters (the
web rebase's commits are unsigned and committed as whoever clicked).

## Restructuring a stack

`gh stack modify` is an **interactive TUI** — an agent can't drive it. Use the
non-interactive teardown-and-rebuild path instead: unstack, restructure the
branches with plain git, then re-create the stack (existing branches are adopted
automatically, in bottom-to-top order).

```bash
gh stack unstack --local        # drop local stack tracking (keeps the GitHub side)
git branch -m old-name new-name # reorder / rename / delete branches as needed
gh stack init db-migrations api-routes frontend  # re-create with the new order
gh stack submit                 # push + recreate the stack on GitHub (needs permission)
```

To tear a stack down entirely: `gh stack unstack` (dissolves the stack on GitHub
and drops local tracking; `--local` keeps the GitHub side). Merged/queued PRs
can't be unstacked.

> If the user is driving `gh stack` themselves, `gh stack modify` is the
> ergonomic interactive option (keys: `x` drop, `d`/`u` fold down/up, `i`/`I`
> insert, `Shift+↓`/`Shift+↑` reorder, `r` rename, `Ctrl+S` apply) — but you
> can't operate it, so hand it to them.

## Merging

**`gh pr merge` does not work for stacked PRs — use `gh stack merge`.** It merges
every PR up to and including the one you pick, bottom-up, in a single atomic
all-or-nothing operation (via GitHub's async Merge API). **Publishing — get
explicit permission before merging anything.**

```bash
gh stack merge              # interactive: pick how far up + merge method
gh stack merge 42           # merge everything up to and including PR #42
gh stack merge --yes --squash
```

Merge the top PR to land the whole stack; merge a lower PR for a partial land
(the PRs above stay open and are auto-rebased onto the updated base). If the base
uses a merge queue, the stack enters the queue together. After merging, run
`gh stack sync` to update local branches.

Notes: all PRs below your target must also pass their checks/reviews before the
stack can land; bypassing merge requirements and auto-merge are not yet supported
for stacked PRs.

## Discovering flags

Run any subcommand with `--help` for its full flag list (e.g.
`gh stack submit --help`). The commands that publish to the remote —
`submit`, `push`, `sync`, `merge`, and `unstack` (without `--local`) — all need
the user's explicit go-ahead first.

Full docs: https://github.github.com/gh-stack/
