---
name: downshift
description: Re-explain the previous response for a reader one seniority level below the one it was written for. Each repeat run goes one level lower. Use on /downshift, "downshift", or "explain it one level simpler".
disable-model-invocation: true
---

# Downshift

Re-explain the last substantive response for a reader one rung lower on the ladder below. Each run moves down one rung, so repeated runs get simpler.

| Rung | Reader | Already knows | Needs from you |
| --- | --- | --- | --- |
| 1 | Staff engineer | The system, its neighbors, the tradeoffs | The decision and what it changes |
| 2 | Senior engineer | The stack and common design patterns | This system's specifics |
| 3 | Mid-level engineer | The language and the everyday tools | Why it's built this way, with the source's pattern names explained |
| 4 | Junior engineer | How to write and run code | Each domain term defined on first use, steps in order |
| 5 | Intern | Programming basics from school | The problem before the fix, and one small concrete example |
| 6 | Non-engineer | How to use software | What it does for people, with no code |
| 7 | Ten-year-old | Everyday life | Short sentences and everyday words |

## Find the source and the rung

1. **Source.** Use the most recent response that is not a downshift. Downshift replies, including the floor line, are never a source. Always rewrite from that source, not from the last downshift, so each rung loses detail on purpose rather than through repeated paraphrase.
2. **Rung.** If an earlier downshift of the same source exists, go one rung below its label. Otherwise, place the source on the ladder by what it assumes the reader knows, and go one rung below that. If you can't tell, treat the source as rung 2.
3. **Floor.** If the last downshift was rung 7, say in one line that this is already the simplest version, and stop.

## Rewrite

- Open with the label `**Downshift: <reader>**` on its own line, then the explanation. The label is how the next run finds the current rung.
- Keep the source's main point as the first thing you say.
- Simpler means fewer ideas at once, not fewer words. At each rung, cut at least one detail the previous downshift kept that the new reader can do without.
- Name the actual thing. Replace a vague reference such as "the test", "the gap", "this", or "the resident" with the specific thing it points to. Define every term the new reader wouldn't know in a short clause, or use plain words instead. A label the source coined and a ticket nickname need that definition at every rung, because no reader outside the thread knows them.
- Keep it true. When a simpler version would be wrong, drop the detail instead of bending it.
- Add no new claims about the subject. Background that a definition needs is fine.
- Keep code blocks through rung 4, and real file, function, and command names through rung 5. From rung 6 down, use no code at all: no code blocks, pseudocode, diffs, or config. A show-me diagram or tree labeled in everyday words is still allowed there.
- From rung 6 down, you may use one everyday comparison when it matches how the thing actually works. This is the one exception to deslop rule 32.
- Don't announce the rewrite ("here's a simpler version"), recap the source, or offer to go further.

Write it through the [**deslop**](../deslop/SKILL.md) and [**show-me**](../show-me/SKILL.md) skills, within the code limits above.
