---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, onboarding mental models. Use why for motivation."
disable-model-invocation: true
---

# How

Explore the codebase to answer "how does X work?" questions. Produce architectural explanations at the level of a senior engineer onboarding onto a subsystem, enough to build a working mental model, not so much that it reads like annotated source code.

Answer narrow questions in the main thread. For a larger subsystem with substantial, independent areas, use available subagents to explore those areas in parallel. Give each explorer the question, its scope, and `references/explorer-prompt.md`. Include the absolute path of any sibling skill it needs. Keep exploration read-only. Choose a model suited to the task when the environment offers a choice. Review the findings and write the explanation yourself. If subagents are unavailable, explore the same areas in the main thread.

## 1. Assess complexity

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

- **Simple** (a single module, a small utility, or a narrow question such as "Where is this function defined?"): find the answer and explain it yourself. Use `references/explainer-prompt.md` only if its structure helps. Go to step 4.
- **Complex** (a subsystem spanning multiple files or services, a cross-cutting feature, or a full architectural overview): go to step 2.

When in doubt, take the simple path.

## 2. Explore (complex only)

Identify 2 to 4 distinct angles only if the subsystem has independent parts large enough to investigate concurrently. Assign those angles in one batch when subagents are available. Give each explorer `references/explorer-prompt.md` with its angle filled in. If the work follows one connected path, explore it yourself.

## 3. Synthesize (complex only)

Combine the findings yourself. Check overlaps, contradictions, and gaps against the code. Use `references/explainer-prompt.md` to structure the explanation.

## 4. Present

Present your explanation from the code and any verified explorer findings. Apply the sibling **deslop** skill (`../deslop/SKILL.md`) to the prose, and use **show-me** (`../show-me/SKILL.md`) for a visual when it makes a complex flow clearer. Build any HTML artifact with **html-page** (`../html-page/SKILL.md`).

## Output format

The explanation uses the sections defined in `references/explainer-prompt.md`, dropping any that do not apply: Overview, Key Concepts, How It Works, Where Things Live, Gotchas.

<!--
Adapted from https://github.com/cursor/plugins/blob/9580c23696ac8d7abed0c166f2f9918800afb819/pstack/skills/how/SKILL.md

MIT License

Copyright (c) 2026 Lauren Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
-->
