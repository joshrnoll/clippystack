---
name: principle-sensible-comments
description: "Apply whenever you write or edit code, to decide whether a comment belongs and what it says."
disable-model-invocation: true
metadata:
  principle-group: "Design"
  principle-when: "Writing or editing code."
  principle-rule: "Default to no comment, and add one only for what the code can't say."
---

# Sensible Comments

Default to no comment. Most code needs none, and every comment is something a later edit can make false. Add one only when a capable reader would otherwise ask "why?" or make a mistake. If you're unsure, leave it out.

Before you write a comment, try to make it unnecessary. Rename the variable or function, or extract the expression into a well-named function. If the comment would only say what a name or expression means, fix the code instead.

When a comment does belong, it follows these rules:

1. **Explain why, not what.** Never restate the code. Never narrate your change to a reviewer ("now uses the new helper", "fixed the bug here"). That belongs in the commit message.
2. **Record the constraint the code can't show.** Examples are a rate limit, an ordering requirement, or an external contract.
3. **Warn about traps.** If code looks wrong or redundant but isn't, say why before someone "fixes" it.
4. **Link workarounds to their source.** Say what is broken, link the upstream issue or doc you actually found, and say when the workaround can go. Never invent a link.
5. **Doc comments state the contract.** Cover inputs, outputs, errors, and what's out of scope, not how the implementation works. Write one only where the project expects them or the contract isn't obvious from the signature.
6. **Keep comments true.** Don't repeat values the code already holds. When you change code, update or delete the comments it makes false.

The sign that you skipped this is a diff with more comments than the change needed, or comments that repeat the code or describe the change.
