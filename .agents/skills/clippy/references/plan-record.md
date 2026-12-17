# Plan record

How the [pathfinder playbook](../playbooks/pathfinder.md) stores a plan in Linear. The [**plan-graph**](../../plan-graph/SKILL.md) skill reads the same record to draw the plan, so a change here may need a change there.

A plan is one root ticket and its sub-issues:

- The **root ticket** holds the problem, the end state, what is out of scope, the constraints, and the open questions. It is a ticket of kind `plan`.
- Each **step** is a sub-issue of the root. A `blockedBy` relation between two steps sets their order. plan-graph draws each of these relations as an arrow.
- The **decision log** is the root ticket's comments.
- The root and every step carry the plan's label.

## Plan id

A plan id is a short lowercase slug, a hyphen, and six random hex characters, such as `queue-migration-3f9a1c`. The slug keeps the label readable on a ticket. The suffix keeps two plans with the same slug apart. Generate the suffix with this command. Never make one up.

```sh
python3 -c 'import secrets; print(secrets.token_hex(3))'
```

- The slug is 30 characters or fewer.
- Pathfinder generates the id when the user approves the write. A draft page shows the slug alone.
- Before you create the label, search `list_issue_labels` for `plan:<id>`. If the label exists, generate a new suffix.
- The id never changes after the plan has tickets.

## Label

- The workspace has one label group named `Plan`, with `groupType: singleSelect`, so a ticket belongs to one plan at most. Create the group only when it is missing. Search `list_issue_labels` with `includeGroups: true` first.
- Each plan has one child label in that group, named `plan:<id>`. Its description holds the plan title and the root ticket's URL.
- Both are workspace labels, not team labels. A sub-issue can belong to any team in the workspace, not only the root's team, so one plan can span teams.
- Add the label to a ticket with `addLabels`. Never pass `labels`, which replaces the ticket's other labels.
- Only the root and the steps the plan created carry the label. A ticket someone else owns is an `external` step. It stays unlabeled and is not a sub-issue of the root.

## Root ticket

Write the root with the [**linear-ticket**](../../linear-ticket/SKILL.md) skill, as kind `plan`. Create it in the team that owns the end state. Its title follows linear-ticket's title rules, such as "Move job dispatch from Redis to SQS". The title has no prefix. A redraw finds the root by its `kind: plan` line, not by its title.

The description says what the plan is now. Edit it with `patch` when the problem, the end state, the scope, the constraints, or the open questions change.

```markdown
**Problem**
<Who has the problem, what it costs them, and why it matters now. The evidence, with links.>

**End state**
- [ ] <condition anyone can check that is true when the plan is done>

**Out of scope**
- <work this plan doesn't do, and where it goes instead>

**Constraints**
- <deadline, freeze, owning team, or risk tolerance>

**Open questions**
- <question whose answer won't change the planned work>. <who answers it>

**How this plan works**
Every ticket with the `plan:<id>` label belongs to this plan. Each step is a sub-issue of this ticket, and blocking relations set their order. Decisions are comments on this ticket. To draw the dependency graph, ask an agent to run plan-graph on this ticket.

**Page:** <artifact URL>

+++ Agent notes

kind: plan
plan: <id>

+++
```

- Leave out a section that has no items, except Problem and End state.
- Add the **Page** line only after the page is published as an artifact. plan-graph publishes to that URL again, so the plan keeps one link.
- plan-graph reads the Problem, End state, Out of scope, and Open questions headings, the Page line, and the `kind:` line. Keep those names.
- Never set a `blockedBy` relation on the root ticket. The root is the plan's header, not a step.

## Steps

Each step is one `pr`, `ops`, or `bug` ticket, written with [**linear-ticket**](../../linear-ticket/SKILL.md). Resolve required spikes and decisions before drafting or drawing the plan. The root and decision log explain the plan, but neither replaces a step's handoff. Keep the step's verified starting point, relevant decisions, required inputs, and acceptance evidence in the ticket body.

For example, “Capture unsuccessful attempts” is not a handoff by itself. “Extend the existing attempt collector; keep its aggregate event unchanged. Given an attempt that ends before completion, a fixture shows it once in the attempt report and not in the completed-only summary” tells a new agent where to start, what to preserve, and what to prove without prescribing the implementation.

Each step has these fields:

- `parentId` set to the root ticket. A step can belong to any team.
- The `plan:<id>` label.
- A `plan: <id>` line in Agent notes, right after the `kind:` line.

```markdown
+++ Agent notes

kind: pr
plan: queue-migration-3f9a1c
<context an agent needs to pick this up>

+++
```

- Each dependency is a `blockedBy` relation, as linear-ticket describes. A step that waits on outside work has a `blockedBy` relation to that outside ticket.
- Cancel a dropped step. Don't delete it, so its history stays on the plan.

## Decision log

Each decision is one comment on the root ticket, posted with `save_comment`:

```markdown
**Decision:** <what was decided>
**Why:** <the reason, in one or two sentences>
**Changes:** <tickets or relations added, removed, or canceled, if any>
```

- When pathfinder first writes the plan, it posts one comment that lists the decisions made while planning.
- After that, it posts one comment for each change to the plan's steps, dependencies, scope, or end state.
- Never edit or delete a past decision. Post a new comment that replaces it, and say which decision it replaces.

## Closing the plan

Linear can close a parent issue when all its sub-issues are done, but that is a per-team setting. Don't rely on it. Close the plan yourself, after the user confirms:

1. Post a final decision comment that records the outcome: done, or abandoned and why.
2. Set the root ticket's state to done. If the user abandoned the plan, set it to canceled.
3. Retire the label with `retire_issue_label`. Existing tickets keep it, so plan-graph can still draw the plan. Nobody can add the label to a new ticket.
