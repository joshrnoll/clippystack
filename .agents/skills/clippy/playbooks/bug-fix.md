### Bug fix

**You own the fix. Find the cause with evidence, then ship the smallest change that removes it.**

Every line you ship traces to evidence. A guard that "might help" is a guess, not a fix, and it doesn't ship. If the fix needs new behavior, finish the fix and route the rest to Feature (`feature.md`).

1. **Reproduce it.** Make the bug happen with a test, a command, or a request you can run again. If it won't reproduce, add logging or narrow the inputs until it does. If it still won't, stop and report what you tried. Don't ship a guess.
2. **Find the cause.** Use [**how**](../../how/SKILL.md) for the subsystem, and [**why**](../../why/SKILL.md) when the bug looks like a regression. List the possible causes, then rule them out with evidence until one is left. Confirm the mechanism, not only the line, before you change code.
3. **Write a failing test** through the interface callers use ([**principle-the-interface-is-the-test-surface**](../../principle-the-interface-is-the-test-surface/SKILL.md)). It must fail for the reason you found in step 2. When a test would be expensive or unclear, keep the step 1 repro instead and say why.
4. **Fix the cause where it lives** ([**principle-deep-modules**](../../principle-deep-modules/SKILL.md)). If the bug is in a module's behavior, fix it inside that module, not at each caller. If every caller would need the same patch, the module is the place.
5. **Make the smallest change that removes the cause** ([**principle-laziness-protocol**](../../principle-laziness-protocol/SKILL.md)). Add no extra guards, retries, or cleanup. Revert anything you changed while hunting that turned out not to matter. Comments follow [**principle-sensible-comments**](../../principle-sensible-comments/SKILL.md).
6. **Verify.** The test and the step 1 repro now pass, and the tests for the modules you changed still pass. Name what you couldn't run ([**principle-name-what-you-didnt-check**](../../principle-name-what-you-didnt-check/SKILL.md)).
7. **Audit the diff.** Read `git diff`. Revert every hunk that doesn't trace to the cause, and keep a list of the problems you left alone.
8. **Own the PR until it is ready** with the [**pull-request**](../../pull-request/SKILL.md) skill.

**Reply:** what was broken, the root cause and the evidence for it, the fix, the repro output before and after the fix verbatim, and the problems you noticed and left alone.
