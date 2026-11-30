---
name: principle-design-it-twice
description: "Apply when choosing an interface for a module that matters, especially a deepening candidate. Your first idea is unlikely to be the best."
disable-model-invocation: true
metadata:
  principle-group: "Design"
  principle-when: "Choosing an interface for a module that matters."
  principle-rule: "Spawn parallel designs under different constraints and compare before committing."
---

# Design It Twice

Your first interface is unlikely to be the best (Ousterhout). Generate radically different designs in parallel and compare them before committing.

1. **Frame the problem space** for the user: the constraints any new interface must satisfy, the dependencies and their categories ([**principle-two-adapters-make-a-seam**](../principle-two-adapters-make-a-seam/SKILL.md)), and a rough code sketch that makes the constraints concrete. It is not a proposal. Show it, then move straight on. The user reads while the subagents work.
2. **Spawn 3 or more subagents in parallel**, each with a separate technical brief (file paths, coupling details, dependency categories, what sits behind the seam) and a different constraint:
   - Minimize the interface: 1 to 3 entry points, maximum leverage per entry point.
   - Maximize flexibility: support many use cases and extension.
   - Optimize for the most common caller: make the default case trivial.
   - If applicable, design around ports and adapters for cross-seam dependencies.

   Include the design vocabulary and the project's `CONTEXT.md` vocabulary in each brief. Each subagent returns the interface (types, methods, params, invariants, ordering, error modes), a usage example, what the implementation hides, its dependency strategy and adapters, and its tradeoffs.
3. **Present and compare.** Show the designs one at a time, then compare them in prose by depth, locality, and seam placement. Give your own recommendation and why. If elements combine well, propose a hybrid. Be opinionated. The user wants a strong read, not a menu.

The sign that you skipped this is a single proposed interface defended against no alternative.
