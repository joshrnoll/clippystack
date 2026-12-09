### Refactor

**You own the contract. The structure changes and the behavior doesn't.**

A refactor makes a named future change easier. If you find a bug or a missing feature along the way, note it for its own Bug fix (`bug-fix.md`) or Feature (`feature.md`) and leave it alone here. To find what to refactor in the first place, run Architecture review (`architecture-review.md`).

1. **Name the goal.** State the change that should get easier, such as "adding a payment provider touches one module instead of four". If the user didn't name one, propose one and confirm it. The goal is how you tell when the refactor is done.
2. **Pin the behavior.** Before you move code, make sure tests through the interface callers use cover current behavior, odd cases included ([**principle-the-interface-is-the-test-surface**](../../principle-the-interface-is-the-test-surface/SKILL.md)). Write the missing ones. A type check is not a pin.
3. **Find the shallow parts** ([**principle-deep-modules**](../../principle-deep-modules/SKILL.md)). Apply the deletion test to each module in scope, and classify each dependency ([**principle-two-adapters-make-a-seam**](../../principle-two-adapters-make-a-seam/SKILL.md)). Use the terms in [../references/design-vocabulary.md](../references/design-vocabulary.md).
4. **Design the target interface twice** ([**principle-design-it-twice**](../../principle-design-it-twice/SKILL.md)). Skip this only when the interface callers use doesn't change, and say so.
5. **Subtract first.** Delete dead code, one-caller wrappers, and unused options before you build the new shape ([**principle-laziness-protocol**](../../principle-laziness-protocol/SKILL.md)).
6. **Move in small steps** that each keep the pin passing. Migrate every caller and delete the old interface in the same change, with no compatibility shims and no parallel old and new paths. Search strings, docs, and config for every name you change.
7. **Replace the tests, don't layer them.** Delete the unit tests on the shallow modules you removed, and keep the tests at the new interface.
8. **Prove behavior is unchanged.** The pin and the full suite pass. For a large move, also compare old and new output on the same inputs.
9. **Check the goal.** Show that the step 1 change is now easier, for example fewer files to touch or fewer methods to learn. If it isn't, revert.
10. **Audit the diff.** Read `git diff`. Revert every hunk that changes behavior or doesn't serve the goal.
11. **Own the PR until it is ready** with the [**pull-request**](../../pull-request/SKILL.md) skill.

**Reply:** the goal, the structure before and after as a [**show-me**](../../show-me/SKILL.md) diagram, the designs you compared and the one you picked, the pin and the proof that behavior didn't change, what you deleted, and the bugs or features you left for their own task.
