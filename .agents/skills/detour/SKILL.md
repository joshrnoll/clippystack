---
name: detour
description: Teach a concept the user needs for the current task in a fresh thread when available, then pick up where the task paused. Use for /detour, "double-click on X", "pull that thread", or "pause and explain X" when the user wants to understand a prerequisite.
---

# Detour

Teach the missing concept while the original task is paused. Keep track of what the user was trying to do and where to return once they're ready.

## Keep your place

Identify the concept and the sentence or decision that depends on it. Keep track of the next question or step if one remains. Use the user's selection, quote, or the surrounding conversation. Ask which concept they mean only if more than one interpretation would change the explanation.

## Open the detour

When the app can start a fresh conversation the user can reply to, open a separate thread with an empty conversation history. In the first prompt, name the concept and quote or paraphrase the point that prompted the question. Include only the facts the lesson needs. Give the new thread the teaching instructions below. If a link back to the original thread is available, ask the new thread to include it in its first reply.

In the original thread, link to the detour and name the question or step you'll pick up when the user returns. Teach in the original thread if a fresh thread is unavailable or the user asks to stay there.

## Teach the concept

Start with a plain definition. Use one concrete example to show how the concept works in the situation the user is already discussing. When the answer depends on how their system works, read the relevant code or docs and label any hypothetical details. Use [**show-me**](../show-me/SKILL.md) if a small visual would make the mechanism clearer.

Restate the original sentence or recommendation using what you just explained. Keep the task paused for follow-up questions. If the user asks about an earlier prerequisite, explain it and connect it back to the concept that started the detour.

## Resume the task

When the user continues the task in the original thread, respond to their message using the question or step you set aside. If a finding from the detour changes the next step or decision, use that finding. If the user asks to learn the concept and continue in one reply, do both in the original thread.

## Example

### Original thread

> **Clippy.** We should make the payment worker idempotent before enabling retries.
>
> **User.** Double-click on idempotent.
>
> **Clippy.** I opened a detour on idempotency. The next decision here is which ID the worker should send with each payment attempt.

### Detour thread

> **Clippy.** Here it means that retrying the same payment still results in one charge. Suppose the payment provider charges the card, but the worker times out before it gets the response. The worker can send the same payment ID on the retry so the provider can recognize that it already charged the card. That's why we need a way to recognize repeat attempts before we enable retries.

### Return to the original thread

> **User.** Could we use the payment record's ID for each attempt?
>
> **Clippy.** Yes, if each payment record represents one charge. The worker can send the same record ID every time it retries that charge.
