---
name: why
description: "Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Searches available source control, issues, docs, chat, Honeycomb, Elasticsearch, and error tracking, then returns a cited read on decisions and tradeoffs. Use how for runtime behavior."
disable-model-invocation: true
---

# Why

Investigate the motivation and intent behind code. The companion [**how**](../how/SKILL.md) skill answers what the code does and how it works. `why` answers what forces led to its shape.

Investigate a narrow question in the main thread. For a larger question that needs substantial work across independent sources, use available subagents to investigate those sources in parallel. Choose a model suited to evidence gathering when the environment offers a choice. Give investigators the read tools they need. Their tasks are read-only: do not edit files or change external state. If a harness's read-only mode removes required source access, use a mode with that access and keep the task itself read-only. Review the evidence and synthesize it yourself. If subagents are unavailable, investigate the same sources in the main thread.

## Operating Posture

Operate as a **careful, cautious, and precise investigator**. Be honest about what you know vs what you're inferring. Read `references/epistemics.md` for the full confidence framework and phrasing guide. Follow it when you synthesize the evidence.

## Step 1. Understand the Target and the Question

The **target** is usually a chunk of code, a pattern, a feature, or a named design decision. The **question** is usually a design rationale, a tradeoff, a motivating edge case, an external constraint, dead code, or a broad history sweep.

If the target is vague ("why do we do it this way?" with no clear referent), make your best guess from conversation context (open files, recent edits, cursor location, what was just discussed). State your interpretation briefly so the user can redirect if you're off, then proceed.

## Step 2. Establish the Code Anchor

Before investigating or assigning work, build the seed context inline: file paths and line ranges, key symbols (functions, classes, constants), commits touching the target, PR numbers from merge commits (pattern `(#1234)` in the subject line), and any linked ticket IDs. Use `git blame -L <start>,<end> <file>`, `git log --follow -p -- <file>`, and commit messages to trace the relevant history. If the repository host and access are available, read substantive PR bodies and discussion through its tools or CLI (for GitHub, `gh pr view <number> --json title,body,author,createdAt,mergedAt,labels,closingIssuesReferences,comments,reviews`). Share this anchor with every investigator.

## Step 3. Investigate the Evidence Sources

Match the search to the question. For a narrow rationale question, start with the code anchor and the most direct evidence source. Expand when that evidence leaves a gap or conflicts with another source. For a broad history, incident, or consequential design decision, build a complete coverage map and investigate accessible sources. Record empty searches and distinguish unchecked sources from sources that returned no evidence. Use subagents only when multiple source investigations are large enough to run in parallel.

### Discovery

Inspect the available tools, connected apps, local repository, and CLI access before choosing sources or assigning investigators.

Map each available source to one evidence category:

1. Source control history
2. Issue / ticket tracker
3. Long-form documents
4. Real-time team chat
5. Infrastructure observability
6. Error / exception tracking

Source control is available through local git when the target is in a repository; hosted PR access depends on the environment. Classify other sources using tool descriptions, connection details, or CLI capabilities. If a source could fit more than one category, choose the one matching its primary evidence. Record ambiguous cases in the coverage map.

For a broad investigation, assign one investigator per accessible source when two or more substantial searches can run concurrently. Treat local git and hosted PRs as one source-control investigation; investigate Honeycomb and Elasticsearch separately when both are accessible. Dispatch the investigators together. Search a narrow question, a single source, and dependent follow-ups yourself. Keep the coverage record either way.

Each investigator's prompt is `references/investigator-prompt.md` filled in, plus:
- the source playbook `references/sources/<source>.md`, selected from `references/source-playbook.md`
- `references/sources/incident-postmortem.md` **if the target code looks defensive** (null checks, retry logic, timeout handling, rate limiting, feature flags, egress guards, OOM handlers)
- the code anchor and the user's original question

### Evidence categories

Each category below is uniquely positioned to surface one shape of "why", shown after "Best at". Use it to know what to expect back, to name a gap when a category returns empty, and, only in the rare provably-irrelevant case, to justify a skip.

1. **Source control** (git history, available PR tools, code comments, tests). Always investigate when repository history is available. Best at *implementation-time rationale captured during review*.
2. **Issue / ticket tracker** (e.g. Linear, Jira, GitHub Issues, Plane, Shortcut). Best at *the product or business forcing function*. Strongest when the why is external to engineering.
3. **Long-form documents** (e.g. Notion, Confluence, Google Docs, Coda). Best at *long-form design rationale*, written out before it becomes code.
4. **Real-time team chat** (e.g. Slack, Discord, Microsoft Teams, Mattermost). Best at *real-time deliberation that never reached a doc*. Especially important when the source control, ticket, and doc paper trail is thin.
5. **Infrastructure observability** (Honeycomb and Elasticsearch). Search each accessible source. Best at *runtime conditions that may have motivated the code*. Strongest when the target reacts to timeouts, retries, rate limits, or failures.
6. **Error / exception tracking** (e.g. Sentry, Rollbar, Bugsnag, Airbrake). Best at *the specific exceptions and error trajectories that motivated defensive or corrective code*. Strongest for catch blocks, null guards, type checks, retries, and other defenses.

### When to skip a source

Only with an **explicit, written justification** that goes in the final Sources Consulted. Valid reasons are:

- **No accessible tool is available for that source** in this environment. Flag it as a gap, not a choice: "Honeycomb skipped. No connected search tool was available, so its telemetry was not searchable."
- **The source is outside a narrow question's scope.** State the limit: "Only the PR for this function was checked. Team chat and telemetry were not searched, so the answer covers the recorded code-review rationale."
- **The source is provably irrelevant**, not just "probably irrelevant." A high bar: "Error / exception tracking skipped. Target is a build-time script with no runtime code path."

If a single commit or PR directly answers a narrow question, answer inline. State which sources you checked and keep the claim within that evidence.

## Step 4. Synthesize

Combine the findings in the main thread. Use:
1. Your findings and any investigator findings, including null results and sources skipped with justification
2. The code anchor
3. The user's original question
4. The epistemics framework from `references/epistemics.md`
5. The synthesis template from `references/synthesis-template.md`

## Step 5. Present

Present your synthesis to the user. Apply the sibling **deslop** skill (`../deslop/SKILL.md`) to the prose, and use **show-me** (`../show-me/SKILL.md`) when a visual makes the evidence or timeline clearer. Build any HTML artifact with **html-page** (`../html-page/SKILL.md`). Preserve the confidence distinctions from `references/epistemics.md`.

## Output Format

The structure is the one in `references/synthesis-template.md`: The Question, The Code in Question, What We Found, What We Can Reasonably Infer, Competing Hypotheses, What We Don't Know, Sources Consulted, Confidence Summary. Adapt as needed, but keep the confidence separation intact, and keep Sources Consulted as one line per source, including the ones that returned nothing or were skipped, with the reason.

After Sources Consulted, if the user's `why` question is a precursor to changing this code, convert the lineage findings into a Preserve / Change / Avoid / Risk constraint set for planning the change.

## Common Failure Modes to Avoid

- **Recency bias**. Assuming the most recent commit is authoritative. The current shape is often the accretion of many earlier decisions. Trace back.

<!--
Adapted from https://github.com/cursor/plugins/blob/9580c23696ac8d7abed0c166f2f9918800afb819/pstack/skills/why/SKILL.md

MIT License

Copyright (c) 2026 Lauren Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
-->
