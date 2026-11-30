---
name: principle-laziness-protocol
description: "Apply whenever you write or edit code, to keep the change to the smallest one that solves the problem."
disable-model-invocation: true
metadata:
  principle-group: "Design"
  principle-when: "Writing or editing code."
  principle-rule: "Make the smallest change that solves the problem, and remove code before you add it."
---

# Laziness Protocol

Make the smallest change that solves the problem. Measure a change by what a reviewer has to read and what a later editor has to keep true: lines, files, new names, and new interface. Fewer lines beat elegant boilerplate.

1. **Solve the problem you were given.** Don't refactor, rename, reformat, or upgrade code the task doesn't need. If you notice another problem, name it in the reply instead of fixing it.
2. **Reuse before you write.** Look for an existing function, module, or pattern that already does the job. Edit an existing file before you create one.
3. **Remove before you add.** If dead code, a redundant check, or a one-caller wrapper sits where the change goes, delete it first and build on the smaller base.
4. **Build for the callers you have.** Add no parameter, option, flag, or extension point that no current caller uses. Add no guard, validator, or fallback for a case the code can't reach. [**principle-two-adapters-make-a-seam**](../principle-two-adapters-make-a-seam/SKILL.md) applies the same test to seams.
5. **Decide once.** When the same choice would appear in several places, make it in one place and pass the result.
6. **Ship only what the evidence supports.** A change that "might help" is a guess. When a test or a run shows a change did nothing, revert it.

Before you hand the work back, read the full diff. Every hunk must trace to the request. Revert the ones that don't.

The smallest change still goes in the right place. If a patch at one caller would leave the other callers broken, change the module that owns the behavior instead ([**principle-deep-modules**](../principle-deep-modules/SKILL.md)).

The sign that you skipped this is a diff hunk you can't tie to the request.
