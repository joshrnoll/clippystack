---
name: principle-delegate-for-efficiency
description: "Apply when substantial, independent parts of a task can run in parallel."
disable-model-invocation: true
metadata:
  principle-group: "Delegation"
  principle-when: "Substantial independent tasks that can run in parallel."
  principle-rule: "Dispatch them together, then review and synthesize their results in the main thread."
---

# Delegate for Efficiency

Use subagents when two or more substantial parts of a task can run independently at the same time. Separate source investigations, disjoint code changes, and competing designs can justify parallel work. A narrow lookup or a chain in which each step needs the previous result belongs in the main agent loop.

- Size the work first. Use subagents when concurrent progress is worth their setup, coordination, and review cost. Do not dispatch one subagent at a time just to receive a summary.
- Dispatch independent tasks together. Give each subagent the question, scope, relevant files or sources, expected evidence or deliverable, and boundaries. Assign separate files to concurrent editors.
- Choose a model suited to each task when the environment offers a choice. Continue useful main-thread work while the subagents run.
- Keep synthesis and dependent follow-ups in the main thread. Inspect the evidence and edits, resolve conflicts, and write the conclusion yourself. If new independent questions arise, dispatch them together.
- Use targeted reads, tools, and skills to manage context in the main loop. A growing context alone does not justify a serial subagent handoff.

If subagents are unavailable, do the same independent work in the main thread. Batch independent tool calls when possible.

The sign of unnecessary delegation is a lone subagent that reads or edits, returns a summary, and leaves the main agent to reconstruct the context it lost.
