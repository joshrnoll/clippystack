# Architecture review report

What goes on the Architecture review page. Build the page with the **html-page** skill (`../../html-page/SKILL.md` from this file), which owns the template, colors, build steps, and delivery. Diagrams carry the weight. Prose is sparse.

## Layout

The page is one `<main>` with a header, one `<article>` per candidate, and a closing **Top recommendation** section. Give each article an `id` so the recommendation can link to it.

## Header

Repo name, date, the scope you reviewed, and a compact legend: solid box = module, dashed line = seam, red arrow = leakage, filled dark box = deep module. No introduction paragraph. Straight into the candidates.

## Candidate card

The diagrams carry the weight. Prose is plain and uses the glossary terms from [design-vocabulary.md](design-vocabulary.md) without ceremony.

- **Title**: short, names the deepening (e.g. "Collapse the Order intake pipeline").
- **Badge row**: recommendation strength (`Strong` in `--ok`, `Worth exploring` in `--warn`, `Speculative` in `--muted`), plus a tag for the dependency category (`in-process`, `local-substitutable`, `ports & adapters`, `mock`).
- **Files**: a monospaced list.
- **Before / After diagram**: the centrepiece. Two panels side by side, stacked on narrow screens. See patterns below.
- **Problem**: one sentence. What hurts.
- **Solution**: one sentence. What changes.
- **Wins**: bullets, ≤6 words each. e.g. "Tests hit one interface", "Pricing logic stops leaking", "Delete 4 shallow wrappers".
- **ADR callout** (if applicable): one line in a box tinted with `--warn`.

No paragraphs of explanation. If the diagram needs a paragraph to be understood, redraw the diagram.

## Diagram patterns

Pick the pattern that fits the candidate. Mix them. Variety is part of the point. All of them are inline SVG or HTML and CSS, per html-page.

- **Boxes and arrows** (the workhorse for dependencies and call flow). Modules as `<rect>`s, calls as `<line>`s or `<path>`s with a marker arrowhead. Draw leakage edges dashed in `--danger`. In the "after" panel, draw the deep module as one thick, filled box with its absorbed internals faded inside it.
- **Cross-section** (layered shallowness). Stacked horizontal bands for the layers a call passes through. Before: six thin bands each doing nothing. After: one thick band labelled with the consolidated responsibility.
- **Mass diagram** (interface as wide as implementation). Two bars per module, interface and implementation. Before: the interface bar is nearly as tall as the implementation bar. After: a short interface bar beside a tall implementation bar.
- **Call-graph collapse**. Before: a tree of calls as nested boxes. After: the same tree collapsed into one box, with the now-internal calls faded inside it.

## Style

- Editorial, not corporate dashboard. Generous whitespace.
- Color sparingly: `--accent` for the deep module, `--danger` for leakage, `--warn` for warnings.
- Keep each diagram about 320px tall so before and after sit side by side without scrolling.
- Label modules inside diagrams in small uppercase with letter spacing, so they read as schematic rather than UI.
- No interactivity. The report is static.

## Top recommendation section

One larger card. Candidate name, one sentence on why, anchor link to its card. That's it.

## Tone

Plain English, concise, but the architectural nouns and verbs come straight from [design-vocabulary.md](design-vocabulary.md). Concision is not an excuse to drift.

**Use exactly:** module, interface, implementation, depth, deep, shallow, seam, adapter, leverage, locality.

**Never substitute:** component, service, unit (for module) · API, signature (for interface) · boundary (for seam) · layer, wrapper (for module, when you mean module).

**Phrasings that fit the style:**

- "Order intake module is shallow: interface nearly matches the implementation."
- "Pricing leaks across the seam."
- "Deepen: one interface, one place to test."
- "Two adapters justify the seam: HTTP in prod, in-memory in tests."

**Wins bullets** name the gain in glossary terms: *"locality: bugs concentrate in one module"*, *"leverage: one interface, N call sites"*, *"interface shrinks; implementation absorbs the wrappers"*. Don't write *"easier to maintain"* or *"cleaner code"*, because those terms aren't in the glossary and don't earn their place.

Deslop rules 23 and 24 apply (`../../deslop/SKILL.md`). If a sentence could be a bullet, make it a bullet. If a bullet could be cut, cut it. If a term isn't in [design-vocabulary.md](design-vocabulary.md), reach for one that is before inventing a new one.
