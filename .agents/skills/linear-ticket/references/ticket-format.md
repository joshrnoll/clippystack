# Ticket format

The title, body, fields, and relations for every Linear ticket. [../SKILL.md](../SKILL.md) says when to use each part.

## Title

- **`pr`, `ops`, `spike`, `decision`, and `plan`.** An imperative verb phrase that names the change, the question, or the plan's outcome, such as "Add a dispatcher interface for job queues", "Rotate the staging database credentials", or "Decide between standard and FIFO queues".
- **`bug`.** The symptom as a user sees it, such as "Uploads over 2 GB fail with a 413", not "Fix upload bug".
- Keep the title to 70 characters or fewer, in sentence case. Don't add brackets, team prefixes, or kind tags such as `[SPIKE]` unless the team's template puts them there.
- Use the real name of the service, file, flag, or customer-facing feature.

## Default body

Use the default body when the team has no template for the kind. It leads with why, then what, then how someone will know the work is done:

```markdown
<One or two sentences: what is wrong or missing, who it affects, and why it matters now.>

<What this ticket changes, with a show-me view. For a bug, use the bug sections below instead.>

<Kind sections from below.>

**Done when**
- [ ] <condition someone else can check>

**Links**
- <where this came from: Slack thread, incident, PR, doc, or parent plan>

+++ Agent notes

kind: <pr | ops | bug | spike | decision | plan>
<files, commands, queries, prior art, and dead ends an agent needs to pick this up>

+++
```

- **What changes** uses a view from [**show-me**](../../show-me/SKILL.md). Two rules apply only in a ticket. Don't use show-me's HTML page, because the ticket has to read on its own in Linear. Do use `mermaid` when a diagram fits, because Linear draws `mermaid` code blocks as diagrams.
- **Done when** is a checklist of conditions someone else can verify without asking you, such as "the `jobs_dispatched_total{backend="sqs"}` metric covers every job type". Don't write conditions like "code is clean" or "works as expected".
- **Links** holds only links you opened this session. Leave the section out when there are none.
- **Agent notes** is a collapsible Linear section. It opens with `+++ Agent notes` and closes with `+++` on its own line. It starts with `key: value` lines that skills read back. The first line is always `kind:`. A skill that adds its own keys, such as `plan:`, documents them. Free-form detail follows the keys. Never put credentials, tokens, or customer data in Agent notes.

### Kind sections

Add these sections after the what paragraph and before **Done when**.

- **`pr`.** Add **Out of scope** only when a reviewer would otherwise expect that work in the PR.
- **`ops`.** Add **Where**, which names the environment and the system. Add **Rollback**, which says how to undo the action or that it can't be undone. Add **Verify**, the check that shows the action worked.
- **`spike`.** Add **Question**, the one question to answer. Add **Time box**, in days. Add **Output**, the place you will write the answer. Add **Out of scope**.
- **`decision`.** Add **Options**, each with its main trade-off. Add **Decide by**, which names who decides and by when. **Done when** names the place you record the decision.
- **`plan`.** Don't use the default body. Use the root ticket format in the pathfinder playbook's [plan record](../../clippy/references/plan-record.md). Its **End state** checklist takes the place of **Done when**.
- **`bug`.** Replace the what paragraph with **What happens**, **What should happen**, **Steps to reproduce**, **Evidence**, and **Environment**. Evidence holds the error text, IDs, query links, and the time it happened. Say where each piece of evidence came from, and mark anything you inferred but didn't see.

## Team templates

A team template wins over the default body, because the team chose its shape.

1. Keep the template's headings, in its order and with its wording.
2. Fill every placeholder from facts you have. If you don't know a value, write `Unknown` and list it in your reply. Never leave a bracketed placeholder behind.
3. Keep the template's checklists. Check an item only when it is done.
4. If the template has no done condition, add **Done when** after its last section. Add **Links** when you have links. Always add Agent notes last.
5. Pass the template to `save_issue` as `template`, along with your filled `description`. The template applies its labels, state, and project. Your description replaces its body.
6. If `get_template` returns `formFields`, the template is a form. Don't pass a form as `template`, because Linear creates the ticket with the form unanswered. Use the form's sections as headings, and add its labels yourself with `addLabels`.

## Fields

- Set the **team** on every ticket. Use the team the user named, or the team that owns the code or the system. If neither is clear, ask.
- Add **labels** with `addLabels`. Never pass `labels`, which replaces the whole set. Use the team's existing labels from `list_issue_labels`. Create a label only when the user asks, or when a skill such as pathfinder requires it.
- Set **priority** only when the user gives one, or when the evidence settles it, such as an outage. Otherwise leave it empty.
- Set the **assignee** only when the user names one. `me` is the authenticated user.
- Set the **project**, **milestone**, or **cycle** only when the user or a calling skill names one.
- Leave the **estimate** empty unless the user gives one.

## Relations

Link tickets with Linear relations, not with prose:

- Set `blockedBy` on the ticket that waits. Remove a blocker with `removeBlockedBy`.
- Set `relatedTo` on tickets that share context but don't block each other.
- Set `parentId` when the ticket is a step in a pathfinder plan, to the plan's root ticket. Otherwise, set it only when the team already uses sub-issues for this kind of work.
- Set `duplicateOf` when the duplicate check found the same work.
