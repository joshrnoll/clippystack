### Feature

**You own the change. Add the behavior the user asked for with the smallest change, in the module that owns it.**

Feature adds behavior. Bug fix (`bug-fix.md`) corrects wrong behavior, and Refactor (`refactor.md`) changes structure without changing behavior. If the work needs more than one PR, use Pathfinder (`pathfinder.md`).

1. **Pin the request.** State the behavior to add and how you'll know it works: a test, a command, or a visible state. If the request leaves open a choice that changes the code, such as an interface or a behavior users see, ask. Otherwise pick the conventional default and name it in the reply.
2. **Read the code you'll change.** Use [**how**](../../how/SKILL.md) for an unfamiliar subsystem, and read `CONTEXT.md` and any ADRs in the area. List the existing functions and modules that already do part of the job, so you reuse them ([**principle-laziness-protocol**](../../principle-laziness-protocol/SKILL.md)).
3. **Choose where the behavior lives** ([**principle-deep-modules**](../../principle-deep-modules/SKILL.md)). Prefer adding it behind an existing module's interface, so callers learn nothing new. Widen an interface only when a caller needs the new behavior through it. Create a module only when it passes the deletion test. Add no seam that only one adapter would use ([**principle-two-adapters-make-a-seam**](../../principle-two-adapters-make-a-seam/SKILL.md)). If other code will depend on a new interface, apply [**principle-design-it-twice**](../../principle-design-it-twice/SKILL.md) before you write it.
4. **Write the test first** when the project has tests. Test through the interface callers use ([**principle-the-interface-is-the-test-surface**](../../principle-the-interface-is-the-test-surface/SKILL.md)), and watch it fail.
5. **Write the smallest change that makes it pass** ([**principle-laziness-protocol**](../../principle-laziness-protocol/SKILL.md)). Add no refactors, options, or guards the request doesn't need. Comments follow [**principle-sensible-comments**](../../principle-sensible-comments/SKILL.md).
6. **Verify.** Run the new test, the tests for the modules you changed, and the path a user takes when you can reach it. Name what you couldn't run ([**principle-name-what-you-didnt-check**](../../principle-name-what-you-didnt-check/SKILL.md)).
7. **Audit the diff.** Read `git diff`. Revert every hunk that doesn't trace to the request, and keep a list of the problems you left alone.
8. **Own the PR until it is ready** with the [**pull-request**](../../pull-request/SKILL.md) skill.

**Reply:** the behavior you added, the module it lives in and why, how you verified it, the diff size in files and lines, the problems you noticed and left alone, and open decisions.
