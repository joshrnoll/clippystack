---
name: principle-deep-modules
description: "Apply when designing or judging a module's interface, or when a module might be a pass-through."
disable-model-invocation: true
metadata:
  principle-group: "Design"
  principle-when: "Designing or judging a module's interface."
  principle-rule: "Put a lot of behaviour behind a small interface, and apply the deletion test to anything that looks shallow."
---

# Deep Modules

Put a lot of behaviour behind a small interface. Depth is leverage at the interface: how much behaviour a caller or test can exercise per unit of interface they have to learn. The aim is leverage for callers and locality for maintainers. Terms are defined in the [**clippy**](../clippy/SKILL.md) skill's `references/design-vocabulary.md`.

When designing an interface, ask:

- Can I reduce the number of methods?
- Can I simplify the parameters?
- Can I hide more complexity inside?

Depth is a property of the interface, not the implementation. A deep module can be built from small, mockable, swappable parts. They just aren't part of the interface. A module can have **internal seams**, private to its implementation and used by its own tests, as well as the **external seam** at its interface. Don't expose internal seams through the interface just because tests use them.

**The deletion test.** Imagine deleting the module. If complexity vanishes, it was a pass-through. If complexity reappears across N callers, it was earning its keep. A candidate for deepening is one where deleting it would concentrate complexity, not just move it.

The sign that you skipped this is understanding one concept by bouncing between many small modules, or an interface nearly as complex as the code behind it.
