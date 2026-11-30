---
name: catchup
description: Catch the user up on a thread they stepped away from with a short, informal recap of what was asked and answered, what got done, and what's still open. Use on /catchup, "catch me up", or "where were we".
disable-model-invocation: true
---

# Catchup

The user has been away from this thread and is back. Tell them where things stand the way a teammate would if they leaned over and asked "where are we?" Keep it short and informal. After one read, they should be able to pick the thread back up.

Catching up changes nothing. Don't edit files, start new work, or settle open questions on the user's behalf.

## Gather

Read the whole thread, not just the last few turns. If earlier turns were compacted into a summary, work from the summary and say briefly that the early detail is gone.

Pull out four things:

1. **The problem.** What the thread is trying to solve. It may never have been stated outright. Infer it from the user's requests only when they clearly point to one goal. If the goal is unclear, or the thread wandered across unrelated tasks, treat it as unclear rather than guessing.
2. **Asked and answered.** Questions from either side that got settled: what the user asked and the answer, and what you asked and what the user decided.
3. **Done.** Work that finished: files changed, commands run, commits, PRs, tickets, and delegated or background tasks, with their results.
4. **Still open.** Decisions waiting on the user, unanswered questions from either side, and work that hasn't started, is half done, failed, or is blocked.

Things may have moved while the user was away. When a check is cheap, confirm the current state before you report it: `git status` and `git log` for changes and commits, and the status of any background task or delegate this thread started. Don't rerun tests, builds, or long queries. If you can't confirm something, say it's as of earlier in the thread.

## Write

Keep the reply under 300 words. Open with one sentence that names the problem, with no heading. If the thread never made the problem clear, say so in that sentence, for example: "We never pinned down the goal here, but so far it's been a mix of X and Y."

Then use these three sections in this order, with short sentence-case headings, and drop any section that's empty:

- **Asked and answered.** One line per question, giving the question and where it landed.
- **Done.** Outcomes, not the order of events. Group related changes. Mention a dead end only when it explains a current choice ("tried X, it broke Y, so we went with Z").
- **Still open.** Put what's waiting on the user first. End with the one thing you need from them, or the next step you'd take if they say go.

Talk like a peer: contractions, plain words, no jargon the thread didn't already use. Name real things so the user can find them: file paths, PR and ticket numbers, commands, branch names. Skip the preamble and any closing offer. Apply the sibling **deslop** skill (`../deslop/SKILL.md`) to the prose.

## Visuals

Use **show-me** (`../show-me/SKILL.md`) when a picture shows the state faster than prose. Use one visual at most, keep it under about 15 lines, and let it replace prose rather than repeat it. The visual doesn't count toward the 300 words. Good fits:

- A status tree of a multi-step plan, marking each step done, in progress, or open.
- A diff tree of the files or resources the thread changed.
- A small flowchart of an open decision and its options.

Skip the visual for a short thread or a simple state. Keep it inline in the reply; don't build an HTML page unless the user asks for one.

A status tree for the fictional Acme kite catalog looks like this:

```text
kite-catalog
├── ✓ define the CSV columns  DEMO-2, done
├── … validate catalog rows   DEMO-3, in progress
└── ○ run the sample import   waiting on validation
```

## Example

> We're fixing the fictional Acme kite catalog's PDF export.
>
> **Asked and answered**
>
> - You asked why kite names get clipped. The export uses a fixed-width label box.
> - I asked whether to shorten names or wrap them. You picked wrapping.
>
> **Done**
>
> - `demo/export_labels.py` now wraps the names. Unit tests pass locally. The change is still in the working tree.
>
> **Still open**
>
> - Should the label grow taller when a name needs more than two lines?
> - The PDF uses a different font from the preview. I still need to check that both wrap long names.
>
> Next I can export a sample PDF and compare it with the preview.
